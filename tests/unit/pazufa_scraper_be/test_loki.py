import json
import logging
import threading
import time
from collections.abc import Iterator
from dataclasses import replace

import httpx
import pytest

from pazufa_scraper_be import __main__, loki
from pazufa_scraper_be.config import Config
from pazufa_scraper_be.constants import SCRAPER_UUID
from pazufa_scraper_be.loki import ship_logs
from pazufa_scraper_be.pipeline import Stats

CONFIG = Config(
    pardok_api_key="pardok-key",
    api_url="https://pazufa.de",
    api_token="api-token",  # noqa: S106
    observability_username="LogPush",
    observability_password="secret",  # noqa: S106
)

logger = logging.getLogger("test")


class FakeLoki:
    """Records the requests instead of sending them."""

    def __init__(self) -> None:
        """Accept everything at first."""
        self.requests: list[httpx.Request] = []
        self.threads: list[threading.Thread] = []
        self.response: httpx.Response | Exception = httpx.Response(204)
        self.first_responses: list[httpx.Response | Exception] = []
        self.release: threading.Event | None = None

    def handle(self, request: httpx.Request) -> httpx.Response:
        """Answer a request. Logs like the HTTP client would do."""
        self.requests.append(request)
        self.threads.append(threading.current_thread())
        for name in ("httpx", "httpcore.connection"):
            logging.getLogger(name).error("request to Loki")

        if self.release is not None:
            self.release.wait(timeout=10)

        response = self.first_responses.pop(0) if self.first_responses else self.response
        if isinstance(response, Exception):
            raise response

        return response

    @property
    def lines(self) -> list[str]:
        """All shipped lines."""
        return [line for request in self.requests for stream in json.loads(request.content)["streams"] for _, line in stream["values"]]


@pytest.fixture
def fake_loki(monkeypatch: pytest.MonkeyPatch) -> Iterator[FakeLoki]:
    """Replace the network, and make sure that no handler is left behind."""
    fake_loki = FakeLoki()
    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", fake_loki.handle)
    monkeypatch.setattr(loki, "_RETRY_DELAYS_SECONDS", (0, 0, 0))
    root = logging.getLogger()
    handlers = list(root.handlers)
    monkeypatch.setattr(root, "level", logging.INFO)
    logging.getLogger("test").setLevel(logging.INFO)
    yield fake_loki
    assert root.handlers == handlers


def test__ship_logs__sends_labels_and_lines(fake_loki: FakeLoki) -> None:
    """There is one stream per level, and only the agreed labels."""
    before = time.time_ns()
    with ship_logs(config=CONFIG):
        logger.info("Processing %s", "V-1")
        logger.warning("[V-1]: Got 409")
        logger.debug("not logged")

    (request,) = fake_loki.requests
    assert str(request.url) == "http://localhost:3100/loki/api/v1/push"
    assert request.headers["Authorization"] == httpx.BasicAuth("LogPush", "secret")._auth_header
    streams = json.loads(request.content)["streams"]
    labels = {"job": "pazufa_scraper", "scraper_uuid": str(SCRAPER_UUID), "parliament": "BE", "environment": "production"}
    assert [stream["stream"] for stream in streams] == [labels | {"level": "INFO"}, labels | {"level": "WARNING"}]
    assert fake_loki.lines == ["test: Processing V-1", "test: [V-1]: Got 409"]
    timestamp = streams[0]["values"][0][0]
    assert isinstance(timestamp, str)
    assert before - 1000 <= int(timestamp) <= time.time_ns()
    assert fake_loki.threads != [threading.current_thread()]


@pytest.mark.parametrize("missing", ["observability_username", "observability_password"])
def test__ship_logs__is_skipped_without_credentials(fake_loki: FakeLoki, missing: str) -> None:
    """A local run ships nothing."""
    with ship_logs(config=replace(CONFIG, **{missing: None})):
        logger.error("problem")

    assert fake_loki.requests == []


@pytest.mark.parametrize(
    ("response", "num_requests"),
    [(httpx.ConnectError("https://LogPush:secret@loki"), 4), (httpx.Response(500), 4), (httpx.Response(400), 1), (httpx.Response(401), 1)],
)
def test__ship_logs__stops_after_a_failed_push(
    fake_loki: FakeLoki, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], response: httpx.Response | Exception, num_requests: int
) -> None:
    """Only what could be temporary is tried again. Further records are dropped, and the reason is printed without details."""
    monkeypatch.setattr(loki, "_BATCH_SIZE", 1)
    fake_loki.response = response

    with ship_logs(config=CONFIG):
        for n in range(5):
            logger.info("line %d", n)

    assert len(fake_loki.requests) == num_requests
    error = capsys.readouterr().err
    assert error.count("Shipping logs to Loki failed") == 1
    assert ("ConnectError" if isinstance(response, Exception) else "HTTPStatusError") in error
    assert "secret" not in error


@pytest.mark.parametrize("problem", [httpx.Response(429), httpx.Response(503), httpx.ReadTimeout("slow")])
def test__ship_logs__survives_a_temporary_problem(
    fake_loki: FakeLoki, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], problem: httpx.Response | Exception
) -> None:
    """Nothing is lost, the same lines are sent again."""
    monkeypatch.setattr(loki, "_BATCH_SIZE", 1)
    fake_loki.first_responses = [problem, problem]

    with ship_logs(config=CONFIG):
        logger.info("line 1")
        logger.info("line 2")

    assert fake_loki.lines == ["test: line 1"] * 3 + ["test: line 2"]
    assert capsys.readouterr().err == ""


def test__ship_logs__ships_waiting_records_in_batches(fake_loki: FakeLoki, monkeypatch: pytest.MonkeyPatch) -> None:
    """Records can get old while a push is repeated. They must not be pushed one by one afterwards."""
    monkeypatch.setattr(loki, "_MAX_AGE_SECONDS", 5)
    attributes = {"name": "test", "levelno": logging.INFO, "levelname": "INFO", "created": time.time() - 60}
    with ship_logs(config=CONFIG):
        for n in range(100):
            logger.handle(logging.makeLogRecord(attributes | {"msg": f"line {n}"}))

    assert len(fake_loki.requests) == 1
    assert fake_loki.lines == [f"test: line {n}" for n in range(100)]


def test__ship_logs__limits_the_size_of_a_batch(fake_loki: FakeLoki, monkeypatch: pytest.MonkeyPatch) -> None:
    """Loki rejects requests that are too large."""
    monkeypatch.setattr(loki, "_MAX_BATCH_CHARACTERS", 1000)
    with ship_logs(config=CONFIG):
        for _ in range(6):
            logger.info("x" * 400)

    assert [len(json.loads(request.content)["streams"][0]["values"]) for request in fake_loki.requests] == [3, 3]


def test__ship_logs__does_not_wait_forever(fake_loki: FakeLoki, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """The run ends even if Loki does not answer."""
    monkeypatch.setattr(loki, "_STOP_TIMEOUT_SECONDS", 0.05)
    fake_loki.release = threading.Event()

    with ship_logs(config=CONFIG):
        logger.info("line")

    assert "timeout" in capsys.readouterr().err
    fake_loki.release.set()
    fake_loki.threads[0].join(timeout=5)


def test__ship_logs__pushes_while_nothing_is_logged(fake_loki: FakeLoki, monkeypatch: pytest.MonkeyPatch) -> None:
    """So as little as possible is lost if the process is killed."""
    monkeypatch.setattr(loki, "_MAX_AGE_SECONDS", 0.05)
    with ship_logs(config=CONFIG):
        logger.info("line")
        deadline = time.monotonic() + 5
        while not fake_loki.requests and time.monotonic() < deadline:
            time.sleep(0.01)

        assert fake_loki.lines == ["test: line"]


def test__ship_logs__does_not_ship_its_own_requests(fake_loki: FakeLoki, monkeypatch: pytest.MonkeyPatch) -> None:
    """Otherwise, every push would lead to another one."""
    monkeypatch.setattr(loki, "_BATCH_SIZE", 1)
    with ship_logs(config=CONFIG):
        logger.info("line")
        time.sleep(0.05)

    assert fake_loki.lines == ["test: line"]


def test__ship_logs__hides_secrets_and_shortens_lines(fake_loki: FakeLoki, monkeypatch: pytest.MonkeyPatch) -> None:
    """No matter where they come from, tokens and passwords are not shipped. Loki rejects a batch with a too long line."""
    monkeypatch.setattr(loki, "_MAX_LINE_LENGTH", 60)
    with ship_logs(config=CONFIG):
        logger.warning("Headers: api-token, pardok-key, secret")
        logger.warning("x" * 100)

    assert fake_loki.lines == ["test: Headers: ***, ***, ***", f"test: {'x' * 54} [shortened]"]


def test__main__ships_the_error_of_an_aborted_run(fake_loki: FakeLoki, monkeypatch: pytest.MonkeyPatch) -> None:
    """The traceback is part of the line."""

    async def _run(**_: Config) -> Stats:
        msg = "bug"
        raise RuntimeError(msg)

    monkeypatch.setattr(__main__, "run", _run)
    monkeypatch.setenv("PAZUFA_PARDOK_API_KEY", "key")
    monkeypatch.setenv("PAZUFA_OBSERVABILITY_USERNAME", "LogPush")
    monkeypatch.setenv("PAZUFA_OBSERVABILITY_PASSWORD", "secret")

    assert __main__.main([]) == 1

    (line,) = [line for line in fake_loki.lines if "aborted" in line]
    assert line.startswith("pazufa_scraper_be: Run was aborted: bug\nTraceback")
    assert line.endswith("RuntimeError: bug")


@pytest.mark.parametrize("password", ["secret", ""])
@pytest.mark.parametrize(("level", "expected"), [("DEBUG", ["DEBUG", "INFO", "ERROR"]), ("INFO", ["INFO", "ERROR"]), ("ERROR", ["ERROR"])])
def test__main__log_level_is_only_for_std_err(
    fake_loki: FakeLoki, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], password: str, level: str, expected: list[str]
) -> None:
    """Loki gets all debug logs of our package, but not those of other libraries. Without Loki they are not even created. Secrets are always hidden."""
    package_logger = logging.getLogger("pazufa_scraper_be.pipeline")
    is_debug_enabled = []

    async def _run(**_: Config) -> Stats:
        is_debug_enabled.append(package_logger.isEnabledFor(logging.DEBUG))
        for name in (package_logger.name, "LiteLLM", "instructor", "httpx"):
            logging.getLogger(name).debug("DEBUG secret of %s", name)

        package_logger.info("INFO")
        package_logger.error("ERROR")
        return Stats()

    monkeypatch.setattr(__main__, "run", _run)
    monkeypatch.setenv("PAZUFA_PARDOK_API_KEY", "key")
    monkeypatch.setenv("PAZUFA_OBSERVABILITY_USERNAME", "LogPush")
    monkeypatch.setenv("PAZUFA_OBSERVABILITY_PASSWORD", password)

    # NOTE: Without handlers, like in a real run. Otherwise, the level of the root logger would not be set.
    with monkeypatch.context() as patch:
        patch.setattr(logging.getLogger(), "handlers", [])
        patch.setattr(logging.getLogger(), "level", logging.WARNING)
        __main__.main(["--log-level", level])

    printed = [line.partition("[pazufa_scraper_be.pipeline] ")[2] for line in capsys.readouterr().err.splitlines()]
    assert [line.partition(":")[0] for line in printed if line] == expected
    assert is_debug_enabled == [password != "" or level == "DEBUG"]

    shipped = [line for line in fake_loki.lines if "Finished" not in line]
    messages = ["DEBUG *** of pazufa_scraper_be.pipeline", "INFO", "ERROR"] if password else []
    assert sorted(shipped) == sorted(f"pazufa_scraper_be.pipeline: {message}" for message in messages)
