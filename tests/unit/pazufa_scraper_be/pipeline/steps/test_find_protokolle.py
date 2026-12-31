from datetime import UTC, datetime, timedelta

import httpx
import pytest

from pazufa_scraper_be.cache import DokumentCaches, Key
from pazufa_scraper_be.pardok import DokArt, Pdf, ProtokollTyp
from pazufa_scraper_be.pipeline import Item, Stats
from pazufa_scraper_be.pipeline.stats import DokumentCounter
from pazufa_scraper_be.pipeline.steps import FindProtokolle
from tests.unit.pazufa_scraper_be.helpers import BASE_URL, FakeServer, make_vorgang, raw_entwurf, raw_lesung, raw_position

STEM = "AusschussPr/h/h20-3"


def _make_item(*names: str) -> Item:
    pdfs: list[tuple[str, str | None]] = [(f"AusschussPr/h/{name}.pdf", None) for name in names]
    return Item(source=make_vorgang(raw_entwurf(), raw_position(art="A", typ="Ausschussberatung", pdfs=pdfs), raw_lesung("I. Lesung", "3", "05.11.2026")))


def _make_server(*available: str, other_status: int = 404) -> FakeServer:
    return FakeServer(handler=lambda request: httpx.Response(200 if request.url.path.rpartition("/")[-1] in available else other_status))


def _run(server: FakeServer, caches: DokumentCaches, stats: Stats, item: Item) -> list[str]:
    server.run(lambda client: FindProtokolle(caches=caches, client=client, stats=stats).process(item=item))
    return [pdf.path.name for position in item.source.positionen if position.art == DokArt.APr for pdf in position.pdfs]


@pytest.mark.parametrize(
    ("linked", "available", "expected"),
    [
        (["h20-3-bp"], ["h20-3-ip.pdf"], ["h20-3-bp", "h20-3-ip"]),
        (["h20-3-bp", "h20-3-ip-vorab"], ["h20-3-ip.pdf"], ["h20-3-bp", "h20-3-ip"]),
        (["h20-3-wp-vorab"], ["h20-3-bp.pdf"], ["h20-3-bp", "h20-3-wp-vorab"]),
        (["h20-3-bp"], [], ["h20-3-bp"]),
        (["h20.3.b"], ["h20-3-ip.pdf"], ["h20.3.b"]),
        ([], ["h20-3-ip.pdf"], []),
    ],
)
def test__finds_protokolle(caches: DokumentCaches, stats: Stats, linked: list[str], available: list[str], expected: list[str]) -> None:
    """A final version replaces the preliminary one. Without a link of the usual form, there is nothing to derive the address from."""
    item = _make_item(*linked)

    assert _run(server=_make_server(*available), caches=caches, stats=stats, item=item) == expected
    assert item.problems == []


def test__only_asks_for_missing_ausschussprotokolle(caches: DokumentCaches, stats: Stats) -> None:
    """Linked final versions and other documents need no request."""
    server = _make_server("h20-3-ip.pdf")

    _run(server=server, caches=caches, stats=stats, item=_make_item("h20-3-bp"))

    assert [(request.method, str(request.url)) for request in server.requests] == [("HEAD", f"{BASE_URL}/{STEM}-{typ}.pdf") for typ in ("ip", "wp")]
    assert stats.get(DokumentCounter.FOUND_UNLINKED) == 1


@pytest.mark.parametrize(("checked_days_ago", "is_asked"), [(6, False), (7, True)])
def test__missing_protokoll_is_checked_from_time_to_time(caches: DokumentCaches, stats: Stats, *, checked_days_ago: int, is_asked: bool) -> None:
    """The server is not asked in every run."""
    for typ in (ProtokollTyp.Inhalt, ProtokollTyp.Wort):
        cache = caches.get(art=DokArt.APr, pdf=Pdf(url=f"{BASE_URL}/{STEM}-{typ}.pdf"))
        cache[Key.LAST_CHECKED] = datetime.now(tz=UTC) - timedelta(days=checked_days_ago)

    server = _make_server()
    _run(server=server, caches=caches, stats=stats, item=_make_item("h20-3-bp"))

    assert bool(server.requests) == is_asked


def test__result_is_remembered(caches: DokumentCaches, stats: Stats) -> None:
    """A second Vorgang with the same Protokoll causes no further requests, no matter if the PDF is cached or does not exist."""
    server = _make_server("h20-3-ip.pdf")
    _run(server=server, caches=caches, stats=stats, item=_make_item("h20-3-bp"))
    caches.get(art=DokArt.APr, pdf=Pdf(url=f"{BASE_URL}/{STEM}-ip.pdf"))[Key.DOCUMENT] = b"pdf"
    server.requests.clear()

    assert _run(server=server, caches=caches, stats=stats, item=_make_item("h20-3-bp")) == ["h20-3-bp", "h20-3-ip"]
    assert server.requests == []


def test__unclear_answer_is_a_problem(caches: DokumentCaches, stats: Stats) -> None:
    """The Vorgang is processed again in the next run and the server is asked again."""
    item = _make_item("h20-3-bp")
    server = _make_server(other_status=403)

    assert _run(server=server, caches=caches, stats=stats, item=item) == ["h20-3-bp"]
    assert len(item.problems) == 2

    server.requests.clear()
    _run(server=server, caches=caches, stats=stats, item=item)
    assert len(server.requests) == 2


def test__broken_connection_is_a_problem(caches: DokumentCaches, stats: Stats) -> None:
    """The linked Protokolle are still used."""

    def fail(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(message="broken", request=request)

    item = _make_item("h20-3-bp")

    assert _run(server=FakeServer(handler=fail), caches=caches, stats=stats, item=item) == ["h20-3-bp"]
    assert len(item.problems) == 2
