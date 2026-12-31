import logging
import re
from datetime import UTC, datetime, timedelta
from http import HTTPStatus
from typing import Self

import httpx

from pazufa_scraper_be.cache import DokumentCaches, Key
from pazufa_scraper_be.constants import DOCUMENT_CHECK_MODIFIED_EVERY_DAYS
from pazufa_scraper_be.pardok import DokArt, Pdf, Position, ProtokollTyp
from pazufa_scraper_be.pipeline.base import Item
from pazufa_scraper_be.pipeline.stats import DokumentCounter, Stats

logger = logging.getLogger(__name__)

_PROTOKOLL_URL_PATTERN = re.compile(r"(?P<stem>.+)-(bp|ip|wp)(-vorab)?\.pdf", flags=re.IGNORECASE)


class FindProtokolle:
    """Adds Ausschussprotokolle that are published but not linked by PARDOK.

    The API sometimes misses a Protokoll or only links its preliminary version. All Protokolle of a Sitzung have the same address except for their
    typ, e.g. ``h19-105-bp.pdf`` and ``h19-105-ip.pdf``, so we ask the server for the missing ones.
    """

    def __init__(self: Self, caches: DokumentCaches, client: httpx.AsyncClient, stats: Stats) -> None:
        """Initialize the step."""
        self._caches = caches
        self._client = client
        self._stats = stats

    async def process(self: Self, item: Item) -> None:
        """Add the missing Protokolle to the Positionen."""
        positionen = []
        for position in item.source.positionen:
            found = [pdf for pdf in get_missing_protokolle(position=position) if await self._is_available(item=item, position=position, pdf=pdf)]
            positionen.append(add_protokolle(position=position, found=found))

        item.source = item.source.model_copy(update={"positionen": tuple(positionen)})

    async def _is_available(self: Self, item: Item, position: Position, pdf: Pdf) -> bool:
        """Whether the PDF exists. The server is only asked from time to time."""
        cache = self._caches.get(art=position.art, pdf=pdf)
        if Key.DOCUMENT in cache:
            return True

        last_checked = cache.get_last_checked()
        if last_checked is not None and datetime.now(tz=UTC) - last_checked < timedelta(days=DOCUMENT_CHECK_MODIFIED_EVERY_DAYS):
            return False

        problem = None
        try:
            response = await self._client.request(method="HEAD", url=pdf.url)

        except httpx.TransportError as error:
            problem = f"Could not request {pdf.url}: {error!r}"

        else:
            if response.status_code == HTTPStatus.OK:
                self._stats.increment(DokumentCounter.FOUND_UNLINKED)
                logger.info("[%s - %s]: Found a Protokoll that PARDOK does not link: %s", item.source.id, position.id, pdf.url)
                return True

            if response.status_code != HTTPStatus.NOT_FOUND:
                problem = f"Got {response.status_code} status code for URL: {pdf.url}"

        if problem:
            logger.warning("[%s - %s]: %s", item.source.id, position.id, problem)
            item.problems.append(problem)

        else:
            cache.update_last_checked()

        return False


def get_missing_protokolle(position: Position) -> list[Pdf]:
    """Return the usual addresses of all Protokolltypen without a linked final version. Needs at least one link to derive them from."""
    if position.art != DokArt.APr:
        return []

    match = next((match for pdf in position.pdfs if (match := _PROTOKOLL_URL_PATTERN.fullmatch(pdf.url))), None)
    if match is None:
        return []

    linked = {pdf.protokoll_typ for pdf in position.pdfs if not pdf.is_vorab}
    return [Pdf(url=f"{match['stem']}-{typ}.pdf", protokoll_typ=typ) for typ in ProtokollTyp if typ not in linked]


def add_protokolle(position: Position, found: list[Pdf]) -> Position:
    """Return the Position with the found Protokolle, which replace the preliminary version of the same typ."""
    if not found:
        return position

    found_typen = {pdf.protokoll_typ for pdf in found}
    order = list(ProtokollTyp)
    pdfs = [*(pdf for pdf in position.pdfs if pdf.protokoll_typ not in found_typen), *found]
    pdfs.sort(key=lambda pdf: order.index(pdf.protokoll_typ) if pdf.protokoll_typ else len(order))
    return position.model_copy(update={"pdfs": tuple(pdfs)})
