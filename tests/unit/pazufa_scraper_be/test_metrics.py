import asyncio
import logging
import threading
import time
from dataclasses import replace
from typing import Any
from unittest.mock import MagicMock

import pazufa_metrics_client
import pytest
from prometheus_client import CollectorRegistry

from pazufa_scraper_be import metrics
from pazufa_scraper_be.config import Config
from pazufa_scraper_be.constants import SCRAPER_UUID
from pazufa_scraper_be.llm import LLMConnector
from pazufa_scraper_be.metrics import push_metrics
from pazufa_scraper_be.pipeline import Stats
from pazufa_scraper_be.pipeline.stats import DokumentCounter, LLMCounter, ShortTitelCounter, SummaryCounter, TextCounter, VorgangCounter

CONFIG = Config(
    pardok_api_key="key",
    wahlperiode=19,
    api_url="https://pazufa.de",
    api_token="token",  # noqa: S106
    observability_username="LogPush",
    observability_password="secret",  # noqa: S106
)
MODEL = "provider/test-model"


@pytest.fixture
def push(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """Replace the function that sends the metrics."""
    push = MagicMock()
    monkeypatch.setattr(pazufa_metrics_client, "push_to_gateway", push)
    return push


def _push(stats: Stats, config: Config = CONFIG, connector: LLMConnector | None = None) -> None:
    asyncio.run(push_metrics(config=config, stats=stats, runtime_seconds=12.5, connector=connector))


def _get_samples(push: MagicMock) -> dict[str, dict[tuple[str, ...], float]]:
    """Return the values per metric and labels. The labels are sorted by name, and those that are not set are left out."""
    push.assert_called_once()
    registry: CollectorRegistry = push.call_args.kwargs["registry"]
    return {
        metric.name.removeprefix("pazufa_scraper_"): {
            tuple(value for _, value in sorted(sample.labels.items()) if value): sample.value for sample in metric.samples
        }
        for metric in registry.collect()
    }


def _connector(cost_usd: float | None) -> LLMConnector:
    connector = LLMConnector(model=MODEL, api_key="key", timeout_seconds=1)
    connector.prompt_tokens, connector.completion_tokens, connector.reasoning_tokens = 1000, 200, 50
    connector.cost_usd = cost_usd
    return connector


def test__push_metrics__translates_vorgaenge(stats: Stats, push: MagicMock) -> None:
    """Every Vorgang is found once, and the ones without state are the rest."""
    for counter, count in {
        VorgangCounter.TOTAL: 20,
        VorgangCounter.NEW: 3,
        VorgangCounter.CHANGED: 4,
        VorgangCounter.RETRIED: 1,
        VorgangCounter.UNCHANGED: 11,
        VorgangCounter.DROP_INCORRECT: 1,
        VorgangCounter.DROP_NO_STATIONS: 2,
        VorgangCounter.DROP_UNEXPECTED_ERROR: 3,
        VorgangCounter.SUBMIT_ACCEPTED: 5,
        VorgangCounter.SUBMIT_PENDING.with_status_code(409): 1,
        VorgangCounter.SUBMIT_REJECTED.with_status_code(409): 2,
        VorgangCounter.SUBMIT_REJECTED.with_status_code(500): 1,
    }.items():
        stats.increment(counter, by=count)

    _push(stats)

    samples = _get_samples(push)
    assert samples["entities_found"] == {
        ("procedure", "new"): 3,
        ("procedure", "changed"): 4,
        ("procedure", "retried"): 1,
        ("procedure", "cached"): 11,
        ("procedure",): 1,
    }
    assert samples["entities_submitted"] == {
        ("procedure", "accepted"): 5,
        ("procedure", "pending", "409"): 1,
        ("procedure", "rejected", "409"): 2,
        ("procedure", "rejected", "500"): 1,
    }
    assert samples["entities_skipped"]["procedure", "unchanged"] == 11
    assert samples["entities_failed"]["procedure", "incorrect"] == 1
    assert samples["entities_failed"]["procedure", "no_stations"] == 2
    assert samples["entities_failed"]["procedure", "exception"] == 3


def test__push_metrics__translates_documents(stats: Stats, push: MagicMock) -> None:
    """Documents are skipped on purpose or failed."""
    for count, counter in enumerate(
        [
            DokumentCounter.NOT_PUBLISHED,
            DokumentCounter.HELD_BACK,
            DokumentCounter.LEFT_OUT,
            DokumentCounter.DOWNLOAD_FAILED_CONNECTION,
            DokumentCounter.DOWNLOAD_FAILED_INCORRECT_STATUS,
            DokumentCounter.DOWNLOAD_FAILED_NOT_FOUND,
            TextCounter.EXTRACT_FAILED_BROKEN_PDF,
            TextCounter.EXTRACT_FAILED_EMPTY_TEXT,
        ],
        start=1,
    ):
        stats.increment(counter, by=count)

    _push(stats)

    samples = _get_samples(push)
    documents = {name: {key[1]: value for key, value in samples[name].items() if key[0] == "document"} for name in ("entities_skipped", "entities_failed")}
    assert documents == {
        "entities_skipped": {"not_published": 1, "held_back": 2, "left_out": 3},
        "entities_failed": {"download_connection": 4, "download_incorrect_status": 5, "not_found": 6, "broken_pdf": 7, "empty_text": 8},
    }


def test__push_metrics__contains_llm_usage(stats: Stats, push: MagicMock) -> None:
    """All kinds of errors count as failed."""
    stats.increment(LLMCounter.SUMMARIZE_DONE, by=3)
    stats.increment(SummaryCounter.CACHE_HIT, by=4)
    stats.increment(LLMCounter.SUMMARIZE_FAILED_QUOTA)
    stats.increment(LLMCounter.SUMMARIZE_FAILED_EMPTY_SUMMARY)
    stats.increment(ShortTitelCounter.CACHE_HIT, by=5)

    _push(stats, connector=_connector(cost_usd=0.25))

    samples = _get_samples(push)
    assert samples["llmenrichment"] == {
        ("document", "enriched"): 3,
        ("document", "cachehit"): 4,
        ("document", "failed"): 2,
        ("procedure", "Kurztitel", "enriched"): 0,
        ("procedure", "Kurztitel", "cachehit"): 5,
        ("procedure", "Kurztitel", "failed"): 0,
    }
    assert samples["llm_tokens"] == {("prompt",): 1000, ("completion",): 200, ("reasoning",): 50}
    assert samples["llm_cost_usd"] == {(MODEL,): 0.25}


def test__push_metrics__leaves_out_what_is_unknown(stats: Stats, push: MagicMock) -> None:
    """Unknown costs are not 0, but those of an unused LLM are. Without LLM there is nothing to report."""
    connector = _connector(cost_usd=0.25)
    connector._count_response(object())
    _push(stats, connector=connector)
    assert "llm_cost_usd" not in _get_samples(push)

    push.reset_mock()
    _push(stats, connector=_connector(cost_usd=None))
    assert _get_samples(push)["llm_cost_usd"] == {(MODEL,): 0}

    push.reset_mock()
    _push(stats)
    assert not {"llm_tokens", "llm_cost_usd"} & set(_get_samples(push))


def test__push_metrics__describes_the_run(stats: Stats, push: MagicMock) -> None:
    """The group identifies the scraper, the rest are facts about the run."""
    before = time.time()
    _push(stats)

    samples = _get_samples(push)
    assert push.call_args.args == ("http://localhost:9091",)
    assert push.call_args.kwargs["grouping_key"] == {
        "scraper_uuid": str(SCRAPER_UUID),
        "parliament": "BE",
        "environment": "production",
        "electionperiod": "19",
    }
    assert samples["runtime_seconds"] == {(): 12.5}
    assert list(samples["info"].values()) == [1]
    assert before <= samples["last_success_timestamp_seconds"][()] <= time.time()


def test__push_metrics__does_not_block_the_event_loop(stats: Stats, push: MagicMock) -> None:
    """The client is synchronous, so it runs in another thread."""
    threads = []
    push.side_effect = lambda *_, **__: threads.append(threading.current_thread())

    _push(stats)

    assert threads != [threading.current_thread()]


@pytest.mark.parametrize("missing", ["observability_username", "observability_password"])
def test__push_metrics__is_skipped_without_credentials(stats: Stats, push: MagicMock, monkeypatch: pytest.MonkeyPatch, missing: str) -> None:
    """Even if the variable of the client is set, only our setting counts."""
    monkeypatch.setenv("PROMETHEUS_PASSWORD", "other")

    _push(stats, config=replace(CONFIG, **{missing: None}))

    push.assert_not_called()


def test__push_metrics__survives_errors_without_leaking_the_password(
    stats: Stats, push: MagicMock, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Neither a broken connection nor a mistake in our labels breaks the run."""
    push.side_effect = OSError("no connection")
    with caplog.at_level(logging.INFO):
        _push(stats)

    assert "no connection" in caplog.text

    def _build_metrics(**_: Any) -> None:  # noqa: ANN401
        msg = "Incorrect label names"
        raise ValueError(msg)

    monkeypatch.setattr(metrics, "build_metrics", _build_metrics)
    with caplog.at_level(logging.INFO):
        _push(stats)

    assert "Failed to push metrics: ValueError('Incorrect label names')" in caplog.text
    assert "secret" not in caplog.text
    assert {record.levelno for record in caplog.records} == {logging.WARNING}
