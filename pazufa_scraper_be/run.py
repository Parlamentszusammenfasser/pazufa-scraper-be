"""Wires everything together: load the Vorgänge, select the ones to process and run them through the pipeline."""

import logging
import tempfile
import time
from contextlib import AsyncExitStack
from datetime import UTC, datetime
from pathlib import Path

import httpx
import litellm
from pazufa_corelib.api_client import AuthenticatedClient

from pazufa_scraper_be.cache import DokumentCaches
from pazufa_scraper_be.config import Config
from pazufa_scraper_be.corrections import apply_corrections, get_corrections
from pazufa_scraper_be.http import create_httpx_client
from pazufa_scraper_be.llm import LLMConnector
from pazufa_scraper_be.metrics import push_metrics
from pazufa_scraper_be.pardok import GesetzVorgang, PardokApiError, create_pardok_client, load_gesetze
from pazufa_scraper_be.pipeline import Pipeline, Stats, Step
from pazufa_scraper_be.pipeline.stats import VorgangCounter
from pazufa_scraper_be.pipeline.steps import (
    BuildVorgang,
    CreateShortTitel,
    DownloadDocuments,
    DumpVorgang,
    ExtractText,
    FindProtokolle,
    SubmitVorgang,
    SummarizeText,
)
from pazufa_scraper_be.state import Entry, State, create_entry, describe_changes, get_state_dir

logger = logging.getLogger(__name__)

_DOWNLOAD_DELAY_SECONDS = 1


def create_steps(
    config: Config,
    stats: Stats,
    client: httpx.AsyncClient,
    api_client: AuthenticatedClient | None,
    connector: LLMConnector | None,
) -> list[Step]:
    """Create the steps of the pipeline in the order they are executed."""
    started_at = datetime.now(tz=UTC)
    caches = DokumentCaches(cache_dir=config.cache_dir)
    steps: list[Step] = [
        FindProtokolle(caches=caches, client=client, stats=stats),
        DownloadDocuments(caches=caches, client=client, stats=stats),
        ExtractText(caches=caches, stats=stats),
    ]

    if connector is not None:
        steps += [task(caches=caches, connector=connector, model_name=config.llm_model, stats=stats) for task in (SummarizeText, CreateShortTitel)]

    else:
        logger.info("LLM_TOKEN is not set. Skipping LLM usage.")

    steps.append(BuildVorgang(caches=caches, stats=stats))

    if config.debug:
        steps.append(DumpVorgang(debug_dir=config.debug_dir, started_at=started_at, include_volltext=config.debug_include_volltext))

    if api_client is not None:
        error_dir = Path(tempfile.gettempdir()) / "PaZuFa-Berlin" / started_at.strftime("%Y%m%dT%H%M%S") if config.debug else None
        steps.append(SubmitVorgang(client=api_client, stats=stats, error_dir=error_dir))

    else:
        logger.info("API_TOKEN is not set. Will not submit to backend.")

    return steps


async def process_vorgaenge(vorgaenge: list[GesetzVorgang], pipeline: Pipeline, stats: Stats, state: State | None, config: Config) -> None:
    """Run all new and changed Vorgänge through the pipeline.

    Args:
        vorgaenge: All Vorgänge delivered by PARDOK.
        pipeline: Pipeline to use.
        stats: Stats of the run.
        state: Vorgänge known by the backend. If None, all are processed and nothing is remembered.
        config: Settings of the run.
    """
    llm_model = config.llm_model if config.llm_token is not None else None

    pending: list[tuple[GesetzVorgang, Entry]] = []
    for vorgang in vorgaenge:
        entry = create_entry(vorgang=vorgang, llm_model=llm_model)
        if state is not None and not config.full and state.is_up_to_date(id_=vorgang.id, entry=entry):
            stats.increment(VorgangCounter.UNCHANGED)
            logger.debug("[%s]: Unchanged since the backend accepted it, skipped.", vorgang.id)

        else:
            pending.append((vorgang, entry))
            if state is not None:
                _count_state(id_=vorgang.id, state=state, current=entry, stats=stats)

    msg = f"Processing {len(pending)} Gesetze, {len(vorgaenge) - len(pending)} others did not change."
    logger.info(msg)

    for number, (vorgang, entry) in enumerate(pending, start=1):
        msg = f"[{vorgang.id}]: Processing Gesetz {number} of {len(pending)}: '{vorgang.titel}'"
        logger.info(msg)
        item = await pipeline.process(source=vorgang)

        # NOTE: Everything else is processed again in the next run.
        if state is not None and item.is_accepted and not item.problems:
            state.update(id_=vorgang.id, entry=entry)
            state.failed_attempts.remove(id_=vorgang.id)
            logger.debug("[%s]: Remembered as accepted.", vorgang.id)

        elif state is not None:
            state.failed_attempts.add(id_=vorgang.id, fingerprint=entry.fingerprint)
            logger.debug("[%s]: Will be processed again in the next run. Accepted: %s, problems: %d.", vorgang.id, item.is_accepted, len(item.problems))


async def run(config: Config) -> Stats:
    """Execute a complete run. If the PARDOK API fails, nothing is processed, which is logged and visible in the metrics."""
    started = time.monotonic()
    stats = Stats()
    async with AsyncExitStack() as stack:
        httpx_client = await stack.enter_async_context(create_httpx_client(delay_seconds=_DOWNLOAD_DELAY_SECONDS))
        msg = f"Loading Vorgänge of Wahlperiode {config.wahlperiode} from PARDOK."
        logger.info(msg)
        try:
            async with create_pardok_client(api_key=config.pardok_api_key) as pardok_client:
                loaded = await load_gesetze(client=pardok_client, wahlperiode=config.wahlperiode)

        except PardokApiError as error:
            msg = f"Nothing was processed, the next run tries again. {error}"
            logger.error(msg)  # noqa: TRY400
            await push_metrics(config=config, stats=stats, runtime_seconds=time.monotonic() - started, is_success=False)
            return stats

        stats.increment(VorgangCounter.TOTAL, by=len(loaded.vorgaenge) + len(loaded.invalid_ids))
        stats.increment(VorgangCounter.DROP_INCORRECT, by=len(loaded.invalid_ids))
        corrected = apply_corrections(vorgaenge=loaded.vorgaenge, corrections=get_corrections(wahlperiode=config.wahlperiode))
        stats.increment(VorgangCounter.CORRECTED, by=len(corrected.corrected_ids))
        for notice in [*loaded.notices, *corrected.notices]:
            stats.add_notice(notice)

        api_client = None
        state = None
        if config.api_token is not None:
            api_client = await stack.enter_async_context(
                AuthenticatedClient(base_url=config.api_url, token=config.api_token, prefix="", auth_header_name="X-API-Key")
            )
            state = State(directory=get_state_dir(state_dir=config.state_dir, api_url=config.api_url, wahlperiode=config.wahlperiode))
            _report_vanished(state=state, found_ids={vorgang.id for vorgang in loaded.vorgaenge} | set(loaded.invalid_ids), stats=stats)

        connector = None
        if config.llm_token is not None:
            connector = _create_llm_connector(model=config.llm_model, token=config.llm_token, timeout_seconds=config.llm_timeout)

        steps = create_steps(
            config=config,
            stats=stats,
            client=httpx_client,
            api_client=api_client,
            connector=connector,
        )
        await process_vorgaenge(vorgaenge=corrected.vorgaenge, pipeline=Pipeline(steps=steps, stats=stats), stats=stats, state=state, config=config)
        await push_metrics(config=config, stats=stats, runtime_seconds=time.monotonic() - started, connector=connector)

    return stats


def _count_state(id_: str, state: State, current: Entry, stats: Stats) -> None:
    """Count how the data of PARDOK compares to the last attempt. Vorgänge that succeeded with the same data are not counted, e.g. with ``--full``."""
    known = state.get_known_entry(id_=id_)
    failed_fingerprint = state.failed_attempts.get_fingerprint(id_=id_)
    if known is None and failed_fingerprint is None:
        stats.increment(VorgangCounter.NEW)
        logger.debug("[%s]: New, it was not processed before.", id_)

    elif failed_fingerprint == current.fingerprint:
        stats.increment(VorgangCounter.RETRIED)
        logger.debug("[%s]: Retried, the last attempt with the same data did not succeed.", id_)

    elif failed_fingerprint is not None or (known is not None and known.fingerprint != current.fingerprint):
        stats.increment(VorgangCounter.CHANGED)
        logger.debug("[%s]: The data of PARDOK changed since the last attempt.", id_)

    elif known is not None:
        reason = describe_changes(known=known, current=current) or "--full or its age"
        logger.debug("[%s]: The data of PARDOK did not change, but processed again because of: %s.", id_, reason)


def _report_vanished(state: State, found_ids: set[str], stats: Stats) -> None:
    """Report Vorgänge that were submitted once but are not part of PARDOK anymore. We never delete anything at the backend."""
    for id_ in sorted(state.ids - found_ids):
        stats.increment(VorgangCounter.VANISHED)
        stats.add_notice(f"[{id_}]: Vorgang was submitted before, but PARDOK does not list it as Gesetz anymore.")


def _create_llm_connector(model: str, token: str, timeout_seconds: int) -> LLMConnector:
    # NOTE: We handle and log errors on our own.
    logging.getLogger("LiteLLM").setLevel(logging.FATAL)
    logging.getLogger("pazufa_corelib.llm.llm_connector").setLevel(logging.FATAL)
    litellm.suppress_debug_info = True

    return LLMConnector(model=model, api_key=token, timeout_seconds=timeout_seconds)
