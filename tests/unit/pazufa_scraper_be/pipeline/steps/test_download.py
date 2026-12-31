from datetime import UTC, datetime, timedelta

import httpx
import pytest

from pazufa_scraper_be.cache import Cache, DokumentCaches, Key
from pazufa_scraper_be.pardok import GesetzVorgang
from pazufa_scraper_be.pipeline import Item, Stats
from pazufa_scraper_be.pipeline.stats import DokumentCounter
from pazufa_scraper_be.pipeline.steps import DownloadDocuments
from tests.unit.pazufa_scraper_be.helpers import FakeServer, make_vorgang, raw_entwurf, raw_lesung, raw_position

OLD = "Mon, 02 Nov 2026 08:00:00 GMT"
NEW = "Tue, 03 Nov 2026 08:00:00 GMT"


@pytest.fixture
def vorgang() -> GesetzVorgang:
    """Return a Vorgang with one PDF and one Position without."""
    return make_vorgang(raw_entwurf(), raw_position(art="A", typ="Ausschussberatung"))


@pytest.fixture
def cache(caches: DokumentCaches, vorgang: GesetzVorgang) -> Cache:
    """Return the cache of the PDF."""
    position = vorgang.positionen[0]
    return caches.get(art=position.art, pdf=position.pdfs[0])


def _fill(cache: Cache, *, checked_days_ago: int) -> None:
    cache[Key.DOCUMENT] = b"old"
    cache[Key.SUMMARY] = "summary"
    cache[Key.LAST_MODIFIED] = datetime(2026, 11, 2, 8, tzinfo=UTC)
    cache[Key.DOWNLOAD_TIME] = datetime.now(tz=UTC) - timedelta(days=100)
    cache[Key.LAST_CHECKED] = datetime.now(tz=UTC) - timedelta(days=checked_days_ago)


def _run(server: FakeServer, caches: DokumentCaches, stats: Stats, vorgang: GesetzVorgang) -> Item:
    item = Item(source=vorgang)
    server.run(lambda client: DownloadDocuments(caches=caches, client=client, stats=stats).process(item=item))
    return item


def test__downloads_missing_pdf(caches: DokumentCaches, cache: Cache, stats: Stats, vorgang: GesetzVorgang) -> None:
    """The PDF is cached with its metadata. The time is stored as UTC, independent of the local time zone."""
    server = FakeServer(handler=lambda _: httpx.Response(200, content=b"pdf", headers={"Last-Modified": OLD}))

    item = _run(server=server, caches=caches, stats=stats, vorgang=vorgang)

    assert item.problems == []
    assert cache.get_bytes(Key.DOCUMENT) == b"pdf"
    assert cache.get_timestamp(Key.LAST_MODIFIED) == datetime(2026, 11, 2, 8, tzinfo=UTC)
    assert stats.get(DokumentCounter.CACHE_MISS) == stats.get(DokumentCounter.DOWNLOAD_DONE) == stats.get(DokumentCounter.NOT_PUBLISHED) == 1


def test__recently_checked_pdf_needs_no_request(caches: DokumentCaches, cache: Cache, stats: Stats, vorgang: GesetzVorgang) -> None:
    """The server is not asked every time."""
    _fill(cache=cache, checked_days_ago=6)
    server = FakeServer(handler=lambda _: httpx.Response(500))

    _run(server=server, caches=caches, stats=stats, vorgang=vorgang)

    assert server.requests == []
    assert stats.get(DokumentCounter.CACHE_HIT) == 1


@pytest.mark.parametrize(
    ("last_modified", "content", "methods", "is_reset"),
    [
        (OLD, b"old", ["HEAD"], False),
        (NEW, b"old", ["HEAD", "GET"], False),
        (NEW, b"new", ["HEAD", "GET"], True),
    ],
)
def test__old_pdf_is_checked(
    caches: DokumentCaches,
    cache: Cache,
    stats: Stats,
    vorgang: GesetzVorgang,
    last_modified: str,
    content: bytes,
    methods: list[str],
    is_reset: bool,
) -> None:
    """The expensive summary is only dropped if the content really changed."""
    _fill(cache=cache, checked_days_ago=8)
    server = FakeServer(handler=lambda _: httpx.Response(200, content=content, headers={"Last-Modified": last_modified}))

    _run(server=server, caches=caches, stats=stats, vorgang=vorgang)
    _run(server=server, caches=caches, stats=stats, vorgang=vorgang)

    assert [request.method for request in server.requests] == methods
    assert cache.get_bytes(Key.DOCUMENT) == content
    assert (Key.SUMMARY in cache) is not is_reset
    assert stats.get(DokumentCounter.CACHE_RESET) == int(is_reset)


def test__failure_is_a_temporary_problem(caches: DokumentCaches, cache: Cache, stats: Stats, vorgang: GesetzVorgang) -> None:
    """The Vorgang has to be processed again."""
    item = _run(server=FakeServer(handler=lambda _: httpx.Response(404)), caches=caches, stats=stats, vorgang=vorgang)

    assert "404" in item.problems[0]
    assert Key.DOCUMENT not in cache


@pytest.mark.parametrize(
    ("days_ago", "status", "expected"),
    [
        (30, 404, DokumentCounter.DOWNLOAD_FAILED_NOT_FOUND),
        (27, 404, DokumentCounter.DOWNLOAD_FAILED_INCORRECT_STATUS),
        (None, 404, DokumentCounter.DOWNLOAD_FAILED_INCORRECT_STATUS),
        (30, 403, DokumentCounter.DOWNLOAD_FAILED_INCORRECT_STATUS),
    ],
)
def test__missing_pdf_is_not_found_after_some_time(caches: DokumentCaches, stats: Stats, days_ago: int | None, status: int, expected: DokumentCounter) -> None:
    """PDFs are often published later, so a 404 is only suspicious if the document is old. Every failure has exactly one reason."""
    datum = "" if days_ago is None else (datetime.now(tz=UTC) - timedelta(days=days_ago)).strftime("%d.%m.%Y")

    _run(server=FakeServer(handler=lambda _: httpx.Response(status)), caches=caches, stats=stats, vorgang=make_vorgang(raw_entwurf(datum=datum)))

    reasons = (DokumentCounter.DOWNLOAD_FAILED_NOT_FOUND, DokumentCounter.DOWNLOAD_FAILED_INCORRECT_STATUS)
    assert {reason: stats.get(reason) for reason in reasons} == {reason: int(reason == expected) for reason in reasons}


def test__missing_pdf_is_counted_once(caches: DokumentCaches, stats: Stats) -> None:
    """Several Positionen can refer to the same PDF, e.g. a Plenarprotokoll. It is a problem of all of them, but only one PDF is missing."""
    vorgang = make_vorgang(raw_lesung("I. Lesung", "2", "01.01.2026"), raw_lesung("II. Lesung", "2", "01.01.2026"))

    item = _run(server=FakeServer(handler=lambda _: httpx.Response(404)), caches=caches, stats=stats, vorgang=vorgang)

    assert len(item.problems) == 2
    assert stats.get(DokumentCounter.DOWNLOAD_FAILED_NOT_FOUND) == 1


def test__broken_connection_keeps_old_version(caches: DokumentCaches, cache: Cache, stats: Stats, vorgang: GesetzVorgang) -> None:
    """An outdated PDF is better than none."""
    _fill(cache=cache, checked_days_ago=8)

    def _handler(_: httpx.Request) -> httpx.Response:
        msg = "broken"
        raise httpx.ConnectError(msg)

    item = _run(server=FakeServer(handler=_handler), caches=caches, stats=stats, vorgang=vorgang)

    assert "broken" in item.problems[0]
    assert cache.get_bytes(Key.DOCUMENT) == b"old"
