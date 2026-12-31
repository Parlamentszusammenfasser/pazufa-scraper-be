import asyncio
import logging
from collections.abc import Awaitable, Callable
from http import HTTPStatus
from typing import Self

import httpx

logger = logging.getLogger(__name__)

# Crawl responsibly by identifying ourselves (and our website) on the user-agent
USER_AGENT = "Parlamentszusammenfasser (PaZuFa) Berlin Scraper (+https://pazufa.de/)"

MAX_ATTEMPTS = 4
TIMEOUT_SECONDS = 60
DEFAULT_RETRY_AFTER_SECONDS = 60

_READING_METHODS = ("GET", "HEAD")


class RetryTransport(httpx.AsyncBaseTransport):
    """Retries temporary problems and waits if the server asks us to slow down. Only affects reading requests.

    It is a transport, so it works for every httpx client, including the one of the generated API client.
    """

    def __init__(
        self: Self, transport: httpx.AsyncBaseTransport, *, delay_seconds: float = 0, sleep: Callable[[float], Awaitable[None]] = asyncio.sleep
    ) -> None:
        """Initialize the transport.

        Args:
            transport: Sends the requests.
            delay_seconds: Time to wait before every request, to be nice to the server.
            sleep: Function used to wait between attempts, replaceable for tests.
        """
        self._transport = transport
        self._delay_seconds = delay_seconds
        self._sleep = sleep

    async def handle_async_request(self: Self, request: httpx.Request) -> httpx.Response:
        """Send a request and retry if the connection breaks, the server fails or we hit the rate limit.

        Returns:
            The response of the last attempt. Its status can still be an error.

        Raises:
            httpx.TransportError: If the last attempt did not lead to any response.
        """
        if request.method not in _READING_METHODS:
            return await self._transport.handle_async_request(request)

        for attempt in range(MAX_ATTEMPTS):
            is_last_attempt = attempt == MAX_ATTEMPTS - 1
            wait_seconds = float(2**attempt)
            if self._delay_seconds > 0:
                await self._sleep(self._delay_seconds)

            try:
                response = await self._transport.handle_async_request(request)
                # NOTE: The connection can also break while reading the content, so this has to happen here.
                await response.aread()

            except httpx.TransportError as error:
                if is_last_attempt:
                    raise

                problem = repr(error)

            else:
                is_rate_limited = response.status_code == HTTPStatus.TOO_MANY_REQUESTS
                if is_last_attempt or not (is_rate_limited or response.is_server_error):
                    return response

                problem = str(response.status_code)
                if is_rate_limited:
                    wait_seconds = _get_retry_after(response=response)

            msg = f"{request.method} {request.url} failed ({problem}), retrying in {wait_seconds:.0f}s."
            logger.warning(msg)
            await self._sleep(wait_seconds)

        msg = "This should not happen."
        raise RuntimeError(msg)

    async def aclose(self: Self) -> None:
        """Close the underlying transport."""
        await self._transport.aclose()


def _get_retry_after(response: httpx.Response) -> float:
    value = response.headers.get("Retry-After", "")
    return float(value) if value.isdigit() else DEFAULT_RETRY_AFTER_SECONDS


def create_httpx_client(*, delay_seconds: float = 0) -> httpx.AsyncClient:
    """Create a client with our defaults.

    Args:
        delay_seconds: Time to wait before every reading request, to be nice to the server.
    """
    return httpx.AsyncClient(
        headers={"User-Agent": USER_AGENT},
        timeout=TIMEOUT_SECONDS,
        follow_redirects=True,
        transport=RetryTransport(transport=httpx.AsyncHTTPTransport(), delay_seconds=delay_seconds),
    )
