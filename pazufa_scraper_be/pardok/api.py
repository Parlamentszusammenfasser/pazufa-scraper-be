"""Adds what the generated client in ``api_client`` lacks: retries, pagination and error handling."""

import logging
import time
from collections.abc import Awaitable, Callable
from http import HTTPStatus
from typing import Any

import httpx

from pazufa_scraper_be.http import TIMEOUT_SECONDS, USER_AGENT, RetryTransport
from pazufa_scraper_be.pardok.api_client import AuthenticatedClient
from pazufa_scraper_be.pardok.api_client.models import PlenarprotokollDocument, VorgangDocument
from pazufa_scraper_be.pardok.api_client.types import UNSET, Response
from pazufa_scraper_be.pardok.models import get_id

logger = logging.getLogger(__name__)

PARDOK_API_URL = "https://pardok.parlament-berlin.de/api/v1"
MAX_PAGE_SIZE = 200


class PardokApiError(RuntimeError):
    """Raised if the PARDOK API does not deliver a complete and valid answer."""


def create_pardok_client(api_key: str, transport: httpx.AsyncBaseTransport | None = None) -> AuthenticatedClient:
    """Create a client for the PARDOK API.

    Args:
        api_key: Key for the API.
        transport: Replaces the default one, e.g. for tests.
    """
    return AuthenticatedClient(
        base_url=PARDOK_API_URL,
        token=api_key,
        prefix="",
        auth_header_name="X-API-Key",
        headers={"User-Agent": USER_AGENT},
        timeout=httpx.Timeout(TIMEOUT_SECONDS),
        httpx_args={"transport": transport or RetryTransport(transport=httpx.AsyncHTTPTransport())},
    )


_MAX_LOAD_ATTEMPTS = 2


async def load_all[Document: (VorgangDocument, PlenarprotokollDocument)](
    endpoint: Callable[..., Awaitable[Response[Any]]], document_type: type[Document], client: AuthenticatedClient, **filters: list[str]
) -> dict[str, Document]:
    """Load all entities matching the filters from a list endpoint.

    Args:
        endpoint: The ``asyncio_detailed`` function of the endpoint.
        document_type: Type of the entities delivered by this endpoint.
        client: Client for the PARDOK API.
        filters: Filters. They are sent with every page because the cursor only stores a position, not the query.

    Returns:
        Entities by id, in the order of the API.

    Raises:
        PardokApiError: If a request fails or if the number of entities repeatedly differs from the announced one.
    """
    documents: dict[str, Document] = {}
    num_found = 0

    # NOTE: The number also differs if PARDOK gets updated while we read, so a second attempt is worth it.
    for _ in range(_MAX_LOAD_ATTEMPTS):
        previous_ids = set(documents)
        documents, num_delivered, num_found = await _load_pages(endpoint=endpoint, document_type=document_type, client=client, **filters)
        if len(documents) == num_found:
            return documents

        # NOTE: PARDOK contains a few entities twice, e.g. V-5928. An update while we read can also deliver one twice, but hides another one then. As
        # that would not happen the same way again, the list is complete if both attempts agree.
        if num_delivered == num_found and set(documents) == previous_ids:
            msg = f"PARDOK contains {num_delivered - len(documents)} entities for {document_type.__name__} twice."
            logger.warning(msg)
            return documents

    # NOTE: An incomplete list would look like vanished Vorgänge, so we rather stop here.
    msg = f"PARDOK API announced {num_found} entities for {document_type.__name__} but delivered {len(documents)}."
    raise PardokApiError(msg)


async def _load_pages[Document: (VorgangDocument, PlenarprotokollDocument)](
    endpoint: Callable[..., Awaitable[Response[Any]]], document_type: type[Document], client: AuthenticatedClient, **filters: list[str]
) -> tuple[dict[str, Document], int, int]:
    """Load all pages and return the entities by id, how many were delivered including duplicates, and the number announced by the last page."""
    name = document_type.__name__
    documents: dict[str, Document] = {}
    num_delivered = 0
    cursor = UNSET

    while True:
        started = time.monotonic()
        try:
            response = await endpoint(client=client, limit=MAX_PAGE_SIZE, cursor=cursor, **filters)

        # NOTE: The generated code raises all kinds of errors if an answer does not match the specification.
        except (httpx.HTTPError, ValueError, TypeError, KeyError, AttributeError) as error:
            msg = f"PARDOK API request for {name} failed: {error!r}"
            raise PardokApiError(msg) from error

        page = response.parsed
        if response.status_code != HTTPStatus.OK or page is None:
            msg = f"PARDOK API request for {name} failed: {response.status_code.value} {response.content[:200].decode(errors='replace')}"
            raise PardokApiError(msg)

        num_delivered += len(page.documents)
        documents |= {get_id(document): document for document in page.documents}
        cursor = page.cursor
        logger.debug("PARDOK API: %d of %d entities for %s after %.1fs, filters: %s", num_delivered, page.num_found, name, time.monotonic() - started, filters)
        if not cursor:
            return documents, num_delivered, page.num_found
