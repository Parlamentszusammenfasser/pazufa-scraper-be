"""Ships the log to Loki, so it can be read in Grafana next to the metrics."""

import logging
import queue
import sys
import time
from collections import defaultdict
from collections.abc import Collection, Generator, Mapping
from contextlib import contextmanager
from http import HTTPStatus
from logging.handlers import QueueHandler, QueueListener
from typing import Any, Self

import httpx

from pazufa_scraper_be.config import Config
from pazufa_scraper_be.constants import SCRAPER_UUID

logger = logging.getLogger(__name__)

_BATCH_SIZE = 500
# Loki rejects large requests, by default those with more than 4 MB.
_MAX_BATCH_CHARACTERS = 500_000
_MAX_AGE_SECONDS = 30
_REQUEST_TIMEOUT_SECONDS = 10
_STOP_TIMEOUT_SECONDS = 30
# Waiting time before each further attempt, if the reason of a failed push is probably temporary.
_RETRY_DELAYS_SECONDS = (1, 2, 4)
# Loki rejects the entire batch if a line has more than 256 KB.
_MAX_LINE_LENGTH = 60_000
# They log our own requests to Loki, which would lead to further requests.
_IGNORED_LOGGERS = ("httpx", "httpcore")

_PACKAGE_LOGGER = logging.getLogger(__name__.partition(".")[0])


class LokiListener(QueueListener):
    """Collects log records and pushes them in batches, on its own thread, so Loki can not slow down the run.

    A push is repeated a few times if the problem is probably temporary. Shipping stops if that does not help.
    """

    def __init__(self: Self, url: str, auth: tuple[str, str], labels: Mapping[str, str], secrets: Collection[str] = ()) -> None:
        """Initialize the listener.

        Args:
            url: URL of Loki.
            auth: Username and password.
            labels: Labels of all records. The level is added.
            secrets: Values that must never be shipped.
        """
        self._records: queue.SimpleQueue[Any] = queue.SimpleQueue()
        super().__init__(self._records)
        self._url = f"{url.rstrip('/')}/loki/api/v1/push"
        self._auth = auth
        self._labels = labels
        self._secrets = secrets
        # Level, timestamp and line of the collected records.
        self._batch: list[tuple[str, str, str]] = []
        self._batch_characters = 0
        self._batch_started = 0.0
        self._is_broken = False

    def create_handler(self: Self) -> QueueHandler:
        """Return the handler that passes records to this listener."""
        handler = QueueHandler(self._records)
        handler.setFormatter(logging.Formatter("%(name)s: %(message)s"))
        handler.addFilter(lambda record: record.name.partition(".")[0] not in _IGNORED_LOGGERS)
        return handler

    def dequeue(self: Self, block: bool) -> logging.LogRecord:  # noqa: FBT001
        """Return the next record. Pushes the collected ones if there is none for a while or if it was the last one."""
        while True:
            try:
                record = self._records.get(block, timeout=_MAX_AGE_SECONDS)

            except queue.Empty:
                self._push()
                continue

            if record is None:
                self._push()

            return record

    def handle(self: Self, record: logging.LogRecord) -> None:
        """Collect a record and push if there are enough or if the first one was collected a while ago."""
        if self._is_broken:
            return

        # NOTE: Not the time of the record: after a slow push all waiting ones are old, and each would be pushed on its own.
        if not self._batch:
            self._batch_started = time.monotonic()

        line = self._get_line(record=record)
        self._batch.append((record.levelname, str(int(record.created * 1e9)), line))
        self._batch_characters += len(line)
        is_full = len(self._batch) >= _BATCH_SIZE or self._batch_characters >= _MAX_BATCH_CHARACTERS
        if is_full or time.monotonic() - self._batch_started >= _MAX_AGE_SECONDS:
            self._push()

    def stop(self: Self) -> None:
        """Push the remaining records. Gives up after some time, so the run always ends."""
        if self._thread is None:
            return

        self.enqueue_sentinel()
        self._thread.join(timeout=_STOP_TIMEOUT_SECONDS)
        if self._thread.is_alive():
            _print_error("timeout at the end of the run")

        self._thread = None

    def _push(self: Self) -> None:
        batch, self._batch, self._batch_characters = self._batch, [], 0
        if not batch:
            return

        streams = defaultdict(list)
        for level, timestamp, line in batch:
            streams[level].append([timestamp, line])

        payload = {"streams": [{"stream": {**self._labels, "level": level}, "values": values} for level, values in streams.items()]}
        # NOTE: If only the answer got lost, the lines are sent twice. Loki ignores lines it already has.
        for delay in (*_RETRY_DELAYS_SECONDS, None):
            try:
                httpx.post(self._url, json=payload, auth=self._auth, timeout=_REQUEST_TIMEOUT_SECONDS).raise_for_status()

            except Exception as error:  # noqa: BLE001
                if delay is None or not _is_temporary(error=error):
                    self._is_broken = True
                    _print_error(type(error).__name__)
                    return

                time.sleep(delay)

            else:
                return

    def _get_line(self: Self, record: logging.LogRecord) -> str:
        line = record.getMessage()
        for secret in self._secrets:
            line = line.replace(secret, "***")

        return line if len(line) <= _MAX_LINE_LENGTH else f"{line[:_MAX_LINE_LENGTH]} [shortened]"


def _is_temporary(error: Exception) -> bool:
    if isinstance(error, httpx.HTTPStatusError):
        return error.response.status_code == HTTPStatus.TOO_MANY_REQUESTS or error.response.is_server_error

    return isinstance(error, httpx.TransportError)


def _print_error(reason: str) -> None:
    # NOTE: Do not log this, it would be shipped as well. The message of an error could contain the URL, so only its type is printed.
    print(f"Shipping logs to Loki failed and is stopped for this run: {reason}", file=sys.stderr)  # noqa: T201


@contextmanager
def ship_logs(config: Config) -> Generator[None]:
    """Ship everything that is logged in this context, even if it is left with an error. Does nothing without username and password.

    This includes the debug logs of our package, so its level is changed. What is printed has to be filtered by the handler for std err.
    """
    if config.observability_username is None or config.observability_password is None:
        logger.info("OBSERVABILITY_USERNAME or OBSERVABILITY_PASSWORD is not set. Will not ship logs.")
        yield
        return

    listener = LokiListener(
        url=config.loki_url,
        auth=(config.observability_username, config.observability_password),
        labels={"job": "pazufa_scraper", "scraper_uuid": str(SCRAPER_UUID), "parliament": "BE", "environment": config.environment},
        secrets=config.secrets,
    )
    handler = listener.create_handler()
    root = logging.getLogger()
    listener.start()
    root.addHandler(handler)
    previous_level = _PACKAGE_LOGGER.level
    _PACKAGE_LOGGER.setLevel(logging.DEBUG)
    try:
        yield

    finally:
        _PACKAGE_LOGGER.setLevel(previous_level)
        root.removeHandler(handler)
        listener.stop()
