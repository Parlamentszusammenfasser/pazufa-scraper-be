"""Builders for test data. They create raw data as delivered by the API, so tests also cover the parsing."""

import asyncio
import json
from collections.abc import Awaitable, Callable
from typing import Any

import httpx

from pazufa_scraper_be.cache import Cache, DokumentCaches, Key
from pazufa_scraper_be.http import RetryTransport
from pazufa_scraper_be.pardok import Beratungsstand, GesetzVorgang, Position
from pazufa_scraper_be.pardok.api_client.models import VorgangDocument, VorgangDocumentUnterlagenItem

BASE_URL = "https://pardok.example/starweb/adis/citat/VT/20"
VORGANG_ID = "V-1"
TITEL = "Gesetz zur Stärkung der Bibliotheken"

_ids = iter(range(1000, 100_000))


def raw_position(
    art: str,
    typ: str | None = None,
    *,
    id_: str | None = None,
    nummer: str | None = None,
    datum: str | None = None,
    urheber: list[str] | None = None,
    pdfs: list[tuple[str, str | None]] | None = None,
    **fields: str,
) -> dict[str, Any]:
    """Create an entry of ``unterlagen``. PDFs are given as path below ``BASE_URL`` and typ of the Protokoll."""
    raw: dict[str, Any] = {
        "id": [{"main": id_ or f"D-{next(_ids)}"}],
        "dokumentart": [{"main": art}],
        "wahlperiode": [{"main": "20"}],
        "aktualisiert": [{"D": "2026 11 04", "T": "09:31:20"}],
    }
    values = {"drucksachentyp": typ, "dokumentnummer": nummer, "datum": datum, **fields}
    raw |= {key: [{"main": value}] for key, value in values.items() if value is not None}
    if urheber:
        raw["urheber_koerperschaft"] = [{"main": name} for name in urheber]

    if pdfs:
        raw["pdf_url"] = [{"main": f"{BASE_URL}/{path}"} | ({"t": t} if t else {}) for path, t in pdfs]

    return raw


def raw_entwurf(datum: str = "01.11.2026", nummer: str = "0016", **kwargs: Any) -> dict[str, Any]:  # noqa: ANN401
    """Create a Gesetzentwurf of two Fraktionen."""
    defaults: dict[str, Any] = {"typ": "Antrag (Gesetzentwurf)", "urheber": ["CDU", "SPD"], "pdfs": [(f"DruckSachen/d20-{nummer}.pdf", None)]}
    return raw_position(art="D", nummer=nummer, datum=datum, **(defaults | kwargs))


def raw_drucksache(typ: str, nummer: str, datum: str, **kwargs: Any) -> dict[str, Any]:  # noqa: ANN401
    """Create any other Drucksache."""
    return raw_position(art="D", typ=typ, nummer=nummer, datum=datum, pdfs=[(f"DruckSachen/d20-{nummer}.pdf", None)], **kwargs)


def raw_lesung(typ: str, nummer: str, datum: str, **kwargs: Any) -> dict[str, Any]:  # noqa: ANN401
    """Create a debate in the Plenum."""
    return raw_position(art="P", typ=typ, nummer=nummer, datum=datum, pdfs=[(f"PlenarPr/p20-{nummer}-wp.pdf", None)], **kwargs)


def raw_ausschussberatung(ausschuss: str, abkuerzung: str, nummer: str, datum: str, **kwargs: Any) -> dict[str, Any]:  # noqa: ANN401
    """Create a debate in an Ausschuss with Beschluss- and Inhaltsprotokoll."""
    stem = f"AusschussPr/{abkuerzung}/{abkuerzung}20-{nummer}"
    pdfs = [(f"{stem}-ip.pdf", "Inhalt"), (f"{stem}-bp.pdf", "Beschluss")]
    return raw_position(art="A", typ="Ausschussberatung", nummer=nummer, datum=datum, urheber=[ausschuss], pdfs=pdfs, **kwargs)


def raw_gvbl(heft: str, datum: str, verkuendet: str, **kwargs: Any) -> dict[str, Any]:  # noqa: ANN401
    """Create a publication in the Gesetz- und Verordnungsblatt."""
    pdfs = [(f"gvbl/g26{heft}.pdf", None)]
    typ = "Gesetz- und Verordnungsblatt"
    return raw_position(art="G", typ=typ, datum=datum, pdfs=pdfs, heftnummer=heft, jahrgang="2026", verkuendungsdatum=verkuendet, **kwargs)


def raw_vorgang(*positionen: dict[str, Any], id_: str = VORGANG_ID, titel: str = TITEL) -> dict[str, Any]:
    """Create a Vorgang with the given Positionen."""
    return {
        "id": [{"main": id_}],
        "vorgangstyp": [{"main": "Antrag (Gesetzentwurf)"}],
        "wahlperiode": [{"main": "20"}],
        "vorgangsdeskriptor": [{"titel": titel, "deskriptor": "Kultur"}],
        "nebeneintrag": [{"deskriptor": "Bibliothek"}, {"deskriptor": "Kultur"}],
        "unterlagen": list(positionen),
    }


def make_vorgang(*positionen: dict[str, Any], beratungsstaende: dict[str, Beratungsstand] | None = None, **kwargs: str) -> GesetzVorgang:
    """Parse a Vorgang with the given Positionen."""
    staende = {id_: frozenset({stand}) for id_, stand in (beratungsstaende or {}).items()}
    return GesetzVorgang.from_api(document=VorgangDocument.from_dict(raw_vorgang(*positionen, **kwargs)), beratungsstaende=staende)


def make_position(raw: dict[str, Any]) -> Position:
    """Parse a single Position."""
    return Position.from_api(unterlage=VorgangDocumentUnterlagenItem.from_dict(raw))


def fill_caches(caches: DokumentCaches, vorgang: GesetzVorgang) -> None:
    """Pretend that all PDFs were downloaded and their text got extracted."""
    for position in vorgang.positionen:
        for pdf in position.pdfs:
            cache = caches.get(art=position.art, pdf=pdf)
            cache[Key.DOCUMENT] = pdf.url.encode()
            cache[Key.TEXT] = f"Text of {pdf.url}"


def force_expire(cache: Cache, key: Key) -> None:
    """Rewrite metadata to make an entry appear expired."""
    meta_file = cache.backend.directory / f".{key}.metadata"
    data = json.loads(meta_file.read_text())
    data["expires_at"] = "2020-01-01T00:00:00+00:00"
    meta_file.write_text(json.dumps(data))


class FakeServer:
    """Answers HTTP requests without network and records them, as well as the time spent waiting."""

    def __init__(self, handler: Callable[[httpx.Request], httpx.Response]) -> None:
        """Initialize with the function answering the requests."""
        self.requests: list[httpx.Request] = []
        self.waited: list[float] = []
        self._handler = handler

    def handle(self, request: httpx.Request) -> httpx.Response:
        """Record and answer a request."""
        self.requests.append(request)
        return self._handler(request)

    def transport(self, *, delay_seconds: float = 0) -> RetryTransport:
        """Return a transport connected to this server."""
        return RetryTransport(transport=httpx.MockTransport(self.handle), delay_seconds=delay_seconds, sleep=self.sleep)

    async def sleep(self, seconds: float) -> None:
        """Record the time instead of waiting."""
        self.waited.append(seconds)

    def run[T](self, function: Callable[[httpx.AsyncClient], Awaitable[T]], *, delay_seconds: float = 0) -> T:
        """Run the function with a client connected to this server."""

        async def _run() -> T:
            async with httpx.AsyncClient(transport=self.transport(delay_seconds=delay_seconds)) as client:
                return await function(client)

        return asyncio.run(_run())
