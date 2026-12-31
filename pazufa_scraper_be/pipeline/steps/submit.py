import asyncio
import json
import logging
import time
from datetime import UTC, datetime
from http import HTTPStatus
from pathlib import Path
from typing import Self

from pazufa_corelib.api_client import AuthenticatedClient
from pazufa_corelib.api_client.api.vorgang import vorgang_put
from pazufa_corelib.api_client.models import Vorgang
from pazufa_corelib.api_client.types import Unset

from pazufa_scraper_be.constants import SCRAPER_UUID, SUBMISSION_ERROR_GRACE_PERIOD_DAYS
from pazufa_scraper_be.pipeline.base import Item
from pazufa_scraper_be.pipeline.stats import Stats, VorgangCounter
from pazufa_scraper_be.pipeline.steps.dump import write_text

logger = logging.getLogger(__name__)


class SubmitVorgang:
    """Submits the built Vorgang to the PaZuFa API."""

    def __init__(self: Self, client: AuthenticatedClient, stats: Stats, error_dir: Path | None = None) -> None:
        """Initialize the step.

        Args:
            client: Client for the PaZuFa API. The caller opens and closes it.
            stats: Stats of the run.
            error_dir: If given, rejected Vorgänge are saved to ``<error dir>/<status code>/<id>.json``. The backend devs asked for them multiple times.
        """
        self._client = client
        self._stats = stats
        self._error_dir = error_dir

    async def process(self: Self, item: Item) -> None:
        """Submit the Vorgang via HTTP PUT."""
        vorgang = item.vorgang
        if vorgang is None:
            return

        self._stats.increment(VorgangCounter.SUBMIT_ATTEMPT)
        started = time.monotonic()
        response = await vorgang_put.asyncio_detailed(client=self._client, body=vorgang, x_scraper_id=str(SCRAPER_UUID))
        logger.debug("[%s]: Backend answered PUT with status %d after %.1fs.", item.source.id, response.status_code, time.monotonic() - started)

        if response.status_code == HTTPStatus.CREATED:
            self._stats.increment(VorgangCounter.SUBMIT_ACCEPTED)
            item.is_accepted = True
            msg = f"[{item.source.id}]: Submitted '{vorgang.titel}' with {len(vorgang.stationen)} Stationen."
            logger.info(msg)
            return

        content = response.content.decode("utf-8", errors="replace")
        msg = f"[{item.source.id}]: Got {response.status_code} status code when submitting '{vorgang.titel}' to PaZuFa API. Response: {content}"

        if _is_in_grace_period(vorgang=vorgang):
            self._stats.increment(VorgangCounter.SUBMIT_PENDING.with_status_code(response.status_code))
            logger.info(msg)
            return

        self._stats.increment(VorgangCounter.SUBMIT_REJECTED.with_status_code(response.status_code))
        logger.warning(msg)

        if self._error_dir is not None:
            error_file = self._error_dir / str(int(response.status_code)) / f"{item.source.id}.json"
            await asyncio.to_thread(write_text, path=error_file, text=json.dumps(vorgang.to_dict(), indent=2))


def _is_in_grace_period(vorgang: Vorgang) -> bool:
    zp_start = vorgang.stationen[-1].zp_start
    return not isinstance(zp_start, Unset) and (datetime.now(tz=UTC) - zp_start).days < SUBMISSION_ERROR_GRACE_PERIOD_DAYS
