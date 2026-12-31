import asyncio

import httpx
import pytest

from pazufa_scraper_be.pardok import PardokApiError, create_pardok_client
from pazufa_scraper_be.pardok.api import load_all
from pazufa_scraper_be.pardok.api_client.api.vorgang import get_vorgang_list
from pazufa_scraper_be.pardok.api_client.models import VorgangDocument
from tests.unit.pazufa_scraper_be.helpers import FakeServer


def _raw(id_: str) -> dict:
    return {"id": [{"main": id_}]}


def _load_all(server: FakeServer) -> dict[str, VorgangDocument]:
    client = create_pardok_client(api_key="secret", transport=server.transport())
    filters = {"f_wahlperiode": ["20"], "f_vorgangstyp": ["a", "b"]}
    return asyncio.run(load_all(endpoint=get_vorgang_list.asyncio_detailed, document_type=VorgangDocument, client=client, **filters))


def test__load_all__follows_the_cursor_and_repeats_the_filters() -> None:
    """All pages are loaded, and every request carries key and filters."""

    def _handler(request: httpx.Request) -> httpx.Response:
        if request.url.params.get("cursor") == "next":
            return httpx.Response(200, json={"numFound": 2, "documents": [_raw("V-2")]})

        return httpx.Response(200, json={"numFound": 2, "documents": [_raw("V-1")], "cursor": "next"})

    server = FakeServer(handler=_handler)

    assert list(_load_all(server)) == ["V-1", "V-2"]
    assert len(server.requests) == 2
    for request in server.requests:
        assert request.headers["X-API-Key"] == "secret"
        assert request.url.params["f.wahlperiode"] == "20"
        assert request.url.params.get_list("f.vorgangstyp") == ["a", "b"]


def test__load_all__raises_if_incomplete() -> None:
    """Fewer entities than announced are an error."""
    server = FakeServer(handler=lambda _: httpx.Response(200, json={"numFound": 2, "documents": [_raw("V-1")]}))

    with pytest.raises(PardokApiError, match="announced 2 entities for VorgangDocument but delivered 1"):
        _load_all(server)


def test__load_all__accepts_permanent_duplicates() -> None:
    """PARDOK contains a few Vorgänge twice."""
    server = FakeServer(handler=lambda _: httpx.Response(200, json={"numFound": 3, "documents": [_raw("V-1"), _raw("V-2"), _raw("V-1")]}))

    assert list(_load_all(server)) == ["V-1", "V-2"]
    assert len(server.requests) == 2


def test__load_all__raises_if_a_duplicate_hides_another_entity() -> None:
    """An update while we read can move an entity to the next page, so different attempts lead to different duplicates."""
    documents = iter([[_raw("V-1"), _raw("V-1")], [_raw("V-2"), _raw("V-2")]])
    server = FakeServer(handler=lambda _: httpx.Response(200, json={"numFound": 2, "documents": next(documents)}))

    with pytest.raises(PardokApiError, match="delivered 1"):
        _load_all(server)


def test__load_all__retries_if_incomplete() -> None:
    """PARDOK can be updated while we read."""
    documents = iter([[_raw("V-1")], [_raw("V-1"), _raw("V-2")]])
    server = FakeServer(handler=lambda _: httpx.Response(200, json={"numFound": 2, "documents": next(documents)}))

    assert list(_load_all(server)) == ["V-1", "V-2"]


def test__load_all__raises_on_error_status() -> None:
    """The error contains the reason but not the key."""
    server = FakeServer(handler=lambda _: httpx.Response(403, json={"detail": "invalid key"}))

    with pytest.raises(PardokApiError, match=r"403.*invalid key") as error:
        _load_all(server)

    assert "secret" not in str(error.value)


def test__load_all__raises_if_not_reachable() -> None:
    """A broken connection is reported as error of the API."""

    def _handler(_: httpx.Request) -> httpx.Response:
        msg = "broken"
        raise httpx.ConnectError(msg)

    with pytest.raises(PardokApiError, match="broken"):
        _load_all(FakeServer(handler=_handler))


@pytest.mark.parametrize("response", [httpx.Response(200, text="<html>"), httpx.Response(200, json={"numFound": 1, "documents": [{"id": None}]})])
def test__load_all__raises_if_answer_does_not_match_the_specification(response: httpx.Response) -> None:
    """Errors of the generated code are reported as error of the API."""
    with pytest.raises(PardokApiError, match="VorgangDocument failed"):
        _load_all(FakeServer(handler=lambda _: response))


def test__load_all__raises_on_undocumented_status() -> None:
    """The generated code does not know every status."""
    with pytest.raises(PardokApiError, match="404 gone"):
        _load_all(FakeServer(handler=lambda _: httpx.Response(404, text="gone")))
