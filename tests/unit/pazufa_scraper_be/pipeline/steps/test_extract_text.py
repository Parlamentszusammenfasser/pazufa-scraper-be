import asyncio
from typing import Any

import pytest
import xberg

from pazufa_scraper_be.cache import DokumentCaches, Key
from pazufa_scraper_be.pipeline import Item, Stats
from pazufa_scraper_be.pipeline.stats import TextCounter
from pazufa_scraper_be.pipeline.steps import ExtractText, extract_text
from tests.unit.pazufa_scraper_be.helpers import make_vorgang, raw_drucksache, raw_entwurf, raw_lesung


def test__extracts_text_of_cached_pdfs(caches: DokumentCaches, stats: Stats, monkeypatch: pytest.MonkeyPatch) -> None:
    """Existing text is kept, missing PDFs are skipped and empty text is not stored."""
    vorgang = make_vorgang(
        raw_entwurf(),
        raw_lesung("I. Lesung", "2", "12.11.2026"),
        raw_drucksache("Beschlussempfehlung", "0020", "13.11.2026"),
        raw_drucksache("Antrag", "0021", "14.11.2026"),
    )
    new, existing, empty, missing = [caches.get(art=position.art, pdf=position.pdfs[0]) for position in vorgang.positionen]
    new[Key.DOCUMENT] = b"new"
    existing[Key.DOCUMENT] = b"existing"
    existing[Key.TEXT] = "existing"
    empty[Key.DOCUMENT] = b""

    async def _extract_text(document_bytes: bytes, **_: Any) -> str:  # noqa: ANN401
        return document_bytes.decode()

    monkeypatch.setattr(extract_text, "_extract_text", _extract_text)
    asyncio.run(ExtractText(caches=caches, stats=stats).process(item=Item(source=vorgang)))

    assert (new.get_text(Key.TEXT), existing.get_text(Key.TEXT)) == ("new", "existing")
    assert Key.TEXT not in empty
    assert Key.TEXT not in missing
    assert [stats.get(counter) for counter in (TextCounter.EXTRACT_DONE, TextCounter.CACHE_HIT, TextCounter.EXTRACT_FAILED_EMPTY_TEXT)] == [1, 1, 1]


def test__broken_pdf_does_not_stop_the_vorgang(caches: DokumentCaches, stats: Stats) -> None:
    """A file that is no PDF is reported, the others are still extracted."""
    item = Item(source=make_vorgang(raw_entwurf(), raw_lesung("I. Lesung", "2", "12.11.2026")))
    broken, existing = [caches.get(art=position.art, pdf=position.pdfs[0]) for position in item.source.positionen]
    broken[Key.DOCUMENT] = b"\xff\x81\x00" * 50
    existing[Key.DOCUMENT] = b"existing"
    existing[Key.TEXT] = "existing"

    asyncio.run(ExtractText(caches=caches, stats=stats).process(item=item))

    assert Key.TEXT not in broken
    assert len(item.problems) == 1
    assert [stats.get(counter) for counter in (TextCounter.EXTRACT_FAILED_BROKEN_PDF, TextCounter.CACHE_HIT)] == [1, 1]


@pytest.mark.parametrize(
    ("text_layer", "recognized", "expected", "ocr_pages"),
    [
        (["a" * 100, "b" * 100], [], ["a" * 100, "b" * 100], []),
        (["a" * 100, "Seite 2"], ["wrong", "b" * 200], ["a" * 100, "b" * 200], [2]),
        (["", ""], ["a" * 200, "b" * 200], ["a" * 200, "b" * 200], [1, 2]),
        (["a" * 100, "Anlage 1"], ["wrong", ""], ["a" * 100, "Anlage 1"], [2]),
    ],
)
def test__ocr_only_replaces_pages_without_text(
    text_layer: list[str], recognized: list[str], expected: list[str], ocr_pages: list[int], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The text layer is more reliable, so it is kept wherever there is one. Without scanned pages, OCR is not used at all."""
    calls: list[list[int]] = []

    async def _read_pages(document_bytes: bytes, *, ocr_pages: list[int]) -> dict[int, str]:  # noqa: ARG001
        calls.append(ocr_pages)
        return dict(enumerate(recognized if ocr_pages else text_layer, start=1))

    monkeypatch.setattr(extract_text, "_read_pages", _read_pages)
    text = asyncio.run(extract_text._extract_text(document_bytes=b"", log_prefix="[V-1]"))

    assert text == "\n".join(expected)
    assert calls == ([[], ocr_pages] if ocr_pages else [[]])


def test__page_that_can_not_be_recognized_keeps_its_text_layer(monkeypatch: pytest.MonkeyPatch) -> None:
    """The other scanned pages are still read with OCR."""

    async def _read_pages(document_bytes: bytes, *, ocr_pages: list[int]) -> dict[int, str]:  # noqa: ARG001
        if 2 in ocr_pages:
            msg = "Failed to render PDF page 2"
            raise xberg.ParsingError(msg)

        return {1: "a" * 200, 2: "wrong"} if ocr_pages else {1: "", 2: "Seite 2"}

    monkeypatch.setattr(extract_text, "_read_pages", _read_pages)

    assert asyncio.run(extract_text._extract_text(document_bytes=b"", log_prefix="[V-1]")) == "a" * 200 + "\nSeite 2"
