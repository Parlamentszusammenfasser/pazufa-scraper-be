import logging
import time
from typing import Self

import xberg
from pazufa_corelib.normalization import normalize_volltext
from xberg import ExtractInput, ExtractInputKind, ExtractionConfig, OcrConfig, PageConfig

from pazufa_scraper_be.cache import DokumentCaches, Key
from pazufa_scraper_be.pipeline.base import Item
from pazufa_scraper_be.pipeline.stats import Stats, TextCounter

logger = logging.getLogger(__name__)


# NOTE: Scanned pages often have a text layer with nothing but the header or the page number.
_MIN_CHARACTERS_PER_PAGE = 100


def _get_xberg_config(*, ocr_pages: list[int]) -> ExtractionConfig:
    return ExtractionConfig(
        enable_quality_processing=True,
        pages=PageConfig(extract_pages=True),
        use_cache=False,
        ocr=OcrConfig(backend="tesseract", language=["deu"]) if ocr_pages else None,
        force_ocr_pages=ocr_pages or None,
    )


async def _read_pages(document_bytes: bytes, *, ocr_pages: list[int]) -> dict[int, str]:
    """Return the text by page number, using OCR for the given pages and the text layer for all others."""
    extraction_result = await xberg.extract(
        input=ExtractInput(kind=ExtractInputKind.BYTES, bytes=document_bytes),
        config=_get_xberg_config(ocr_pages=ocr_pages),
    )
    return {page.page_number: page.content for page in extraction_result.results[0].pages or []}


async def _recognize_pages(document_bytes: bytes, *, numbers: list[int], log_prefix: str) -> dict[int, str]:
    """Return the text of the given pages using OCR. A page that can not be read, e.g. because its image is too large, does not affect the others."""
    try:
        return await _read_pages(document_bytes=document_bytes, ocr_pages=numbers)

    except xberg.XbergError as error:
        if len(numbers) == 1:
            logger.warning("%s: Could not use OCR for page %d: %s", log_prefix, numbers[0], error)
            return {}

    recognized: dict[int, str] = {}
    for number in numbers:
        pages = await _recognize_pages(document_bytes=document_bytes, numbers=[number], log_prefix=log_prefix)
        recognized[number] = pages.get(number, "")

    return recognized


async def _extract_text(document_bytes: bytes, *, log_prefix: str) -> str:
    """Return the text of a PDF. OCR is only used for the pages with (almost) no text, e.g. a scanned attachment."""
    pages = await _read_pages(document_bytes=document_bytes, ocr_pages=[])
    scanned = [number for number, text in pages.items() if len(text.strip()) < _MIN_CHARACTERS_PER_PAGE]

    if scanned:
        recognized = await _recognize_pages(document_bytes=document_bytes, numbers=scanned, log_prefix=log_prefix)
        # NOTE: Really short pages exist as well, and OCR can miss something.
        pages |= {number: max(pages[number], recognized.get(number, ""), key=len) for number in scanned}

    text = "\n".join(pages.values())
    logger.debug("%s: Read %d pages with %d characters, %d of the pages using OCR.", log_prefix, len(pages), len(text), len(scanned))
    return text


class ExtractText:
    """Extracts plain text from cached PDFs using xberg."""

    def __init__(self: Self, caches: DokumentCaches, stats: Stats) -> None:
        """Initialize the step."""
        self._caches = caches
        self._stats = stats

    async def process(self: Self, item: Item) -> None:
        """Extract the text of all PDFs that do not have one yet."""
        for position in item.source.positionen:
            for pdf in position.pdfs:
                cache = self._caches.get(art=position.art, pdf=pdf)
                log_prefix = f"[{item.source.id} - {position.id}]"
                if Key.DOCUMENT not in cache:
                    logger.debug("%s: No text, because there is no PDF.", log_prefix)
                    continue

                if Key.TEXT in cache:
                    self._stats.increment(TextCounter.CACHE_HIT)
                    logger.debug("%s: Text is cached: %s", log_prefix, cache.name)
                    continue

                self._stats.increment(TextCounter.CACHE_MISS)
                started = time.monotonic()
                try:
                    text = normalize_volltext(await _extract_text(document_bytes=cache.get_bytes(Key.DOCUMENT), log_prefix=log_prefix))

                except xberg.UnsupportedFormatError as error:
                    self._stats.increment(TextCounter.EXTRACT_FAILED_BROKEN_PDF)
                    problem = f"Could not read {pdf.url}: {error}"
                    msg = f"{log_prefix}: {problem}"
                    logger.warning(msg)
                    item.problems.append(problem)
                    continue

                if not text:
                    self._stats.increment(TextCounter.EXTRACT_FAILED_EMPTY_TEXT)
                    msg = f"{log_prefix}: No text extracted from {pdf.url}"
                    logger.warning(msg)
                    continue

                self._stats.increment(TextCounter.EXTRACT_DONE)
                cache[Key.TEXT] = text
                logger.debug("%s: Extracted %d characters in %.1fs: %s", log_prefix, len(text), time.monotonic() - started, cache.name)
