import logging
import time
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from http import HTTPStatus
from typing import Self

import httpx

from pazufa_scraper_be.cache import Cache, DokumentCaches, Key
from pazufa_scraper_be.constants import DOCUMENT_CHECK_MODIFIED_EVERY_DAYS, DOCUMENT_NOT_FOUND_AFTER_DAYS
from pazufa_scraper_be.pipeline.base import Item
from pazufa_scraper_be.pipeline.stats import DokumentCounter, Stats

logger = logging.getLogger(__name__)


class DownloadDocuments:
    """Downloads and caches the PDFs of all Positionen. Cached PDFs are checked for a newer version from time to time."""

    def __init__(self: Self, caches: DokumentCaches, client: httpx.AsyncClient, stats: Stats) -> None:
        """Initialize the step."""
        self._caches = caches
        self._client = client
        self._stats = stats
        self._not_found_urls: set[str] = set()

    async def process(self: Self, item: Item) -> None:
        """Make sure that all PDFs are cached."""
        for position in item.source.positionen:
            if not position.pdfs:
                self._stats.increment(DokumentCounter.NOT_PUBLISHED)
                logger.debug("[%s - %s]: No PDF published yet.", item.source.id, position.id)

            for pdf in position.pdfs:
                cache = self._caches.get(art=position.art, pdf=pdf)
                log_prefix = f"[{item.source.id} - {position.id}]"
                if problem := await self._process_url(url=pdf.url, cache=cache, date=position.datum or position.verkuendet, log_prefix=log_prefix):
                    msg = f"{log_prefix}: {problem}"
                    logger.warning(msg)
                    item.problems.append(problem)

    async def _process_url(self: Self, url: str, cache: Cache, date: datetime | None, log_prefix: str) -> str | None:
        """Download the PDF if necessary and return a description of the problem if that fails."""
        is_cached = Key.DOCUMENT in cache
        if is_cached and not _is_recheck_due(cache=cache):
            self._stats.increment(DokumentCounter.CACHE_HIT)
            logger.debug("%s: Cached: %s", log_prefix, url)
            return None

        started = time.monotonic()
        try:
            if is_cached:
                response = await self._client.request(method="HEAD", url=url)
                if response.status_code != HTTPStatus.OK or not _is_modified(cache=cache, response=response):
                    cache.update_last_checked()
                    self._stats.increment(DokumentCounter.CACHE_HIT)
                    logger.debug("%s: Cached, checked for a newer version (status %d): %s", log_prefix, response.status_code, url)
                    return None

            response = await self._client.request(method="GET", url=url)

        except httpx.TransportError as error:
            self._stats.increment(DokumentCounter.DOWNLOAD_FAILED_CONNECTION)
            return f"Could not request {url}: {error!r}"

        # NOTE: The duration includes our delay before every request.
        logger.debug("%s: Got status %d and %d bytes in %.1fs: %s", log_prefix, response.status_code, len(response.content), time.monotonic() - started, url)
        if response.status_code != HTTPStatus.OK:
            self._count_incorrect_status(url=url, status_code=response.status_code, date=date)
            return f"Got {response.status_code} status code for URL: {url}"

        self._stats.increment(DokumentCounter.DOWNLOAD_DONE)
        if not is_cached:
            self._stats.increment(DokumentCounter.CACHE_MISS)

        # NOTE: The reset also drops the results of the LLM, so we only do it if the content really changed.
        elif cache.get_bytes(Key.DOCUMENT) != response.content:
            self._stats.increment(DokumentCounter.CACHE_RESET)
            cache.reset()
            logger.debug("%s: The PDF was replaced, so its text and LLM results are created again.", log_prefix)

        if last_modified := _get_last_modified(response=response):
            cache[Key.LAST_MODIFIED] = last_modified

        cache[Key.URL] = url
        cache[Key.DOWNLOAD_TIME] = datetime.now(tz=UTC)
        cache[Key.DOCUMENT] = response.content
        cache.update_last_checked()
        msg = f"Downloaded {url}"
        logger.info(msg)
        return None

    def _count_incorrect_status(self: Self, url: str, status_code: int, date: datetime | None) -> None:
        """Count a failed download. A PDF that is still missing long after its date is counted once, no matter how many Positionen refer to it."""
        is_old = date is not None and datetime.now(tz=UTC) - date > timedelta(days=DOCUMENT_NOT_FOUND_AFTER_DAYS)
        if status_code != HTTPStatus.NOT_FOUND or not is_old:
            self._stats.increment(DokumentCounter.DOWNLOAD_FAILED_INCORRECT_STATUS)

        elif url not in self._not_found_urls:
            self._not_found_urls.add(url)
            self._stats.increment(DokumentCounter.DOWNLOAD_FAILED_NOT_FOUND)


def _is_recheck_due(cache: Cache) -> bool:
    last_time = cache.get_last_checked() or cache.get_timestamp(Key.DOWNLOAD_TIME)
    return datetime.now(tz=UTC) - last_time >= timedelta(days=DOCUMENT_CHECK_MODIFIED_EVERY_DAYS)


def _is_modified(cache: Cache, response: httpx.Response) -> bool:
    last_modified = _get_last_modified(response=response)
    if last_modified is None:
        return False

    return Key.LAST_MODIFIED not in cache or cache.get_timestamp(Key.LAST_MODIFIED) != last_modified


def _get_last_modified(response: httpx.Response) -> datetime | None:
    header = response.headers.get("Last-Modified")
    return parsedate_to_datetime(header).astimezone(tz=UTC) if header else None
