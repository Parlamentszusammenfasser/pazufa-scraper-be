"""Pushes the numbers of a run to the Prometheus Pushgateway, so they can be compared with those of the other scrapers."""

import asyncio
import logging
import time
import tomllib
from pathlib import Path
from typing import Self

from pazufa_metrics_client import PazufaMetricsClient
from prometheus_client import pushadd_to_gateway

from pazufa_scraper_be.config import Config
from pazufa_scraper_be.constants import SCRAPER_UUID
from pazufa_scraper_be.llm import LLMConnector
from pazufa_scraper_be.pipeline.stats import SHORT_TITEL_COUNTERS, SUMMARY_COUNTERS, DokumentCounter, LLMTaskCounters, Stats, TextCounter, VorgangCounter

logger = logging.getLogger(__name__)

_PYPROJECT_FILE = Path(__file__).parents[1] / "pyproject.toml"

_VORGANG = PazufaMetricsClient.ENTITY_PROCEDURE
_DOKUMENT = PazufaMetricsClient.ENTITY_DOCUMENT

# NOTE: Reasons and fields are the ones of the BW scraper where they mean the same, so a dashboard fits both.
_FOUND = {
    PazufaMetricsClient.STATE_NEW: VorgangCounter.NEW,
    PazufaMetricsClient.STATE_CHANGED: VorgangCounter.CHANGED,
    PazufaMetricsClient.STATE_RETRIED: VorgangCounter.RETRIED,
    PazufaMetricsClient.STATE_CACHED: VorgangCounter.UNCHANGED,
}
_SKIPPED = {
    (_VORGANG, "unchanged"): VorgangCounter.UNCHANGED,
    (_DOKUMENT, "not_published"): DokumentCounter.NOT_PUBLISHED,
    (_DOKUMENT, "held_back"): DokumentCounter.HELD_BACK,
    (_DOKUMENT, "left_out"): DokumentCounter.LEFT_OUT,
}
_FAILED = {
    (_VORGANG, "incorrect"): VorgangCounter.DROP_INCORRECT,
    (_VORGANG, "no_stations"): VorgangCounter.DROP_NO_STATIONS,
    (_VORGANG, "exception"): VorgangCounter.DROP_UNEXPECTED_ERROR,
    (_DOKUMENT, "download_connection"): DokumentCounter.DOWNLOAD_FAILED_CONNECTION,
    (_DOKUMENT, "download_incorrect_status"): DokumentCounter.DOWNLOAD_FAILED_INCORRECT_STATUS,
    (_DOKUMENT, "not_found"): DokumentCounter.DOWNLOAD_FAILED_NOT_FOUND,
    (_DOKUMENT, "broken_pdf"): TextCounter.EXTRACT_FAILED_BROKEN_PDF,
    (_DOKUMENT, "empty_text"): TextCounter.EXTRACT_FAILED_EMPTY_TEXT,
}
_SUBMITTED_WITH_STATUS_CODE = {
    # NOTE: Not part of the client. The backend rejected it as well, but we expect that.
    "pending": VorgangCounter.SUBMIT_PENDING,
    PazufaMetricsClient.RESULT_REJECTED: VorgangCounter.SUBMIT_REJECTED,
}


class _MetricsClient(PazufaMetricsClient):
    def push_add(self: Self) -> None:
        """Push without deleting metrics that are missing now. ``pushMetrics`` replaces all of them, so the time of the last success would be lost."""
        pushadd_to_gateway(
            self._host,
            job=self._job_name,
            grouping_key=self._grouping_key(),
            registry=self._registry,
            handler=self._pazufa_prometheus_pushgateway_authhandler,
        )


async def push_metrics(config: Config, stats: Stats, runtime_seconds: float, connector: LLMConnector | None = None, *, is_success: bool = True) -> None:
    """Push the metrics of a run. Does nothing without password. A failure is only logged.

    Args:
        config: Settings of the run.
        stats: Stats of the run.
        runtime_seconds: Duration of the run.
        connector: LLM connector used in the run, if any. It counts tokens and costs.
        is_success: Whether the run is complete. If not, the time of the last success does not change.
    """
    if config.observability_username is None or config.observability_password is None:
        logger.info("OBSERVABILITY_USERNAME or OBSERVABILITY_PASSWORD is not set. Will not push metrics.")
        return

    try:
        client = build_metrics(config=config, stats=stats, runtime_seconds=runtime_seconds, connector=connector, is_success=is_success)
        # NOTE: Both block. The first one logs the result and network errors on its own.
        await asyncio.to_thread(client.pushMetrics if is_success else client.push_add)

    except Exception as error:  # noqa: BLE001
        msg = f"Failed to push metrics: {error!r}"
        logger.warning(msg)


def build_metrics(config: Config, stats: Stats, runtime_seconds: float, connector: LLMConnector | None, *, is_success: bool) -> _MetricsClient:
    """Translate the numbers of a run into metrics, see ``push_metrics`` for the arguments."""
    client = _MetricsClient(host=config.prometheus_url, username=config.observability_username, password=config.observability_password)
    client.setScraperUUID(str(SCRAPER_UUID)).setParliament(client.PARLIAMENT_BE).setEnvironment(config.environment).setElectionPeriod(config.wahlperiode)

    _add_vorgaenge(client=client, stats=stats)
    for (entity, reason), counter in _SKIPPED.items():
        client.increaseMetricEntitiesSkipped(amount=stats.get(counter), entity=entity, reason=reason)

    for (entity, reason), counter in _FAILED.items():
        client.increaseMetricEntitiesFailed(amount=stats.get(counter), entity=entity, reason=reason)

    if connector is not None:
        _add_enrichment(client=client, stats=stats, entity=_DOKUMENT, field=None, counters=SUMMARY_COUNTERS)
        _add_enrichment(client=client, stats=stats, entity=_VORGANG, field="Kurztitel", counters=SHORT_TITEL_COUNTERS)
        _add_llm_usage(client=client, connector=connector)

    client.increaseMetricRuntime(seconds=runtime_seconds)
    client.registerMetric("info", ["version"])
    client.increaseMetric("info", amount=1, labels={"version": _get_version()})
    if is_success:
        client.registerMetric("last_success_timestamp_seconds")
        client.increaseMetric("last_success_timestamp_seconds", amount=time.time())

    return client


def _add_vorgaenge(client: PazufaMetricsClient, stats: Stats) -> None:
    for state, counter in _FOUND.items():
        client.increaseMetricEntitiesFound(amount=stats.get(counter), entity=_VORGANG, state=state)

    # NOTE: The others have no state, e.g. because they are invalid or processed again without a change. So the sum is the total.
    without_state = stats.get(VorgangCounter.TOTAL) - sum(stats.get(counter) for counter in _FOUND.values())
    client.increaseMetricEntitiesFound(amount=without_state, entity=_VORGANG)

    client.increaseMetricEntitiesSubmitted(amount=stats.get(VorgangCounter.SUBMIT_ACCEPTED), entity=_VORGANG, result=client.RESULT_ACCEPTED)
    for result, counter in _SUBMITTED_WITH_STATUS_CODE.items():
        for status_code, count in stats.get_by_status_code(counter=counter).items():
            client.increaseMetricEntitiesSubmitted(amount=count, entity=_VORGANG, result=result, statuscode=status_code)


def _add_enrichment(client: PazufaMetricsClient, stats: Stats, entity: str, field: str | None, counters: LLMTaskCounters) -> None:
    results = {
        client.RESULT_ENRICHED: [counters.done],
        client.RESULT_CACHEHIT: [counters.cache_hit],
        client.RESULT_FAILED: [
            counters.failed_provider,
            counters.failed_temporary,
            counters.failed_quota,
            counters.failed_rate_limit,
            counters.failed_validation,
            counters.failed_empty,
        ],
    }
    for result, result_counters in results.items():
        client.increaseMetricLLMEnrichment(amount=sum(map(stats.get, result_counters)), entity=entity, result=result, field=field)


def _add_llm_usage(client: PazufaMetricsClient, connector: LLMConnector) -> None:
    client.registerMetric("llm_tokens", ["type"])
    # NOTE: Reasoning is part of completion, so do not sum up all types.
    tokens = {"prompt": connector.prompt_tokens, "completion": connector.completion_tokens, "reasoning": connector.reasoning_tokens}
    for type_, amount in tokens.items():
        client.increaseMetric("llm_tokens", amount=amount, labels={"type": type_})

    # NOTE: Unknown costs are not 0, so there is no metric then.
    if (cost := connector.total_cost_usd) is not None:
        client.registerMetric("llm_cost_usd", ["model"])
        client.increaseMetric("llm_cost_usd", amount=cost, labels={"model": connector.model})


def _get_version() -> str:
    # NOTE: The scraper is not installed as package, so there is no metadata to read it from.
    return tomllib.loads(_PYPROJECT_FILE.read_text(encoding="utf-8"))["project"]["version"]
