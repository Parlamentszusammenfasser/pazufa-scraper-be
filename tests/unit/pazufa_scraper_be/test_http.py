from collections.abc import AsyncIterator

import httpx
import pytest

from pazufa_scraper_be.http import MAX_ATTEMPTS
from tests.unit.pazufa_scraper_be.helpers import FakeServer

URL = "https://pardok.example/x"


def _server(*responses: httpx.Response | Exception) -> FakeServer:
    remaining = iter(responses)

    def _handler(_: httpx.Request) -> httpx.Response:
        response = next(remaining)
        if isinstance(response, Exception):
            raise response

        return response

    return FakeServer(handler=_handler)


def test__retry_transport__retries_temporary_problems() -> None:
    """Broken connections and server errors are retried with increasing waiting time."""
    server = _server(httpx.ConnectError("broken"), httpx.Response(503), httpx.Response(200))

    response = server.run(lambda client: client.request(method="GET", url=URL))

    assert response.status_code == 200
    assert server.waited == [1, 2]


@pytest.mark.parametrize(("header", "expected"), [("7", 7), ("Wed, 21 Oct 2026 07:28:00 GMT", 60), (None, 60)])
def test__retry_transport__waits_as_long_as_the_rate_limit_demands(header: str | None, expected: int) -> None:
    """The Retry-After header is respected."""
    server = _server(httpx.Response(429, headers={"Retry-After": header} if header else {}), httpx.Response(200))

    server.run(lambda client: client.request(method="GET", url=URL))

    assert server.waited == [expected]


def test__retry_transport__does_not_retry_client_errors() -> None:
    """Asking again would not change the answer."""
    server = _server(httpx.Response(404))

    assert server.run(lambda client: client.request(method="GET", url=URL)).status_code == 404
    assert server.waited == []


def test__retry_transport__gives_up_eventually() -> None:
    """The last response is returned, the last error is raised."""
    server = _server(*[httpx.Response(500)] * MAX_ATTEMPTS)
    assert server.run(lambda client: client.request(method="GET", url=URL)).status_code == 500

    server = _server(*[httpx.ConnectError("broken")] * MAX_ATTEMPTS)
    with pytest.raises(httpx.ConnectError):
        server.run(lambda client: client.request(method="GET", url=URL))


def test__retry_transport__waits_before_every_request_if_configured() -> None:
    """The delay is applied to every request."""
    server = _server(httpx.Response(200))

    server.run(lambda client: client.request(method="GET", url=URL), delay_seconds=1)

    assert server.waited == [1]


def test__retry_transport__retries_if_connection_breaks_while_reading() -> None:
    """The status alone does not mean that the PDF arrived completely."""

    class _BrokenStream(httpx.AsyncByteStream):
        async def __aiter__(self) -> AsyncIterator[bytes]:
            yield b"half"
            msg = "broken"
            raise httpx.ReadError(msg)

    server = _server(httpx.Response(200, stream=_BrokenStream()), httpx.Response(200, content=b"complete"))

    assert server.run(lambda client: client.request(method="GET", url=URL)).content == b"complete"
    assert server.waited == [1]


def test__retry_transport__does_not_repeat_writing_requests() -> None:
    """Otherwise, e.g. a notification could be sent twice."""
    server = _server(httpx.Response(503))

    assert server.run(lambda client: client.request(method="POST", url=URL)).status_code == 503
    assert server.waited == []
