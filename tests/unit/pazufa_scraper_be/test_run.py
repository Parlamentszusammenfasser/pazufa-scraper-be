"""Tests for a complete run. Only the network and the text extraction are replaced."""

import asyncio
import json
import logging
from dataclasses import replace
from pathlib import Path
from typing import Any

import httpx
import pazufa_metrics_client
import pytest
from prometheus_client import CollectorRegistry

from pazufa_scraper_be import __main__, metrics, run, state
from pazufa_scraper_be.config import Config
from pazufa_scraper_be.corrections import CORRECTIONS, DropPosition
from pazufa_scraper_be.pardok import PardokApiError
from pazufa_scraper_be.pipeline import Stats
from pazufa_scraper_be.pipeline.stats import VorgangCounter
from pazufa_scraper_be.pipeline.steps import extract_text
from tests.unit.pazufa_scraper_be.helpers import raw_entwurf, raw_lesung, raw_vorgang


class FakeWorld:
    """PARDOK and the backend."""

    def __init__(self) -> None:
        """Start with two Vorgänge."""
        self.vorgaenge = [raw_vorgang(raw_entwurf(nummer=f"000{n}", id_=f"D-{n}"), id_=f"V-{n}") for n in (1, 2)]
        self.missing_pdfs: set[str] = set()
        self.api_status = 200
        self.backend_status = 201
        self.submitted: list[str] = []
        self.requests: list[httpx.Request] = []

    def handle(self, request: httpx.Request) -> httpx.Response:
        """Answer requests to PARDOK (API and PDFs) and to the backend."""
        self.requests.append(request)
        path = request.url.path
        if request.method == "PUT":
            self.submitted.append(json.loads(request.content)["ids"][0]["id"])
            return httpx.Response(self.backend_status)

        if path.endswith(".pdf"):
            return httpx.Response(404 if path.rpartition("/")[-1] in self.missing_pdfs else 200, content=path.encode())

        documents = self.vorgaenge if path.endswith("/vorgang") else []
        return httpx.Response(self.api_status, json={"numFound": len(documents), "documents": documents})

    def pop_submitted(self) -> list[str]:
        """Return what was submitted since the last call."""
        submitted, self.submitted = self.submitted, []
        return submitted


@pytest.fixture
def world(monkeypatch: pytest.MonkeyPatch) -> FakeWorld:
    """Replace network and text extraction."""
    world = FakeWorld()

    async def _extract_text(document_bytes: bytes, **_: Any) -> str:  # noqa: ANN401
        return document_bytes.decode()

    async def _handle(_: Any, request: httpx.Request) -> httpx.Response:  # noqa: ANN401
        return world.handle(request)

    monkeypatch.setattr(extract_text, "_extract_text", _extract_text)
    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", _handle)
    monkeypatch.setattr(run, "_DOWNLOAD_DELAY_SECONDS", 0)
    return world


def _run(tmp_path: Path, **kwargs: Any) -> Stats:  # noqa: ANN401
    config = Config(pardok_api_key="key", api_token="token", observability_username="user", cache_dir=tmp_path, state_dir=tmp_path / "state")  # noqa: S106
    return asyncio.run(run.run(config=replace(config, **kwargs)))


@pytest.mark.usefixtures("pushed")
@pytest.mark.parametrize("backend_status", [201, 409])
def test__backend_only_gets_put_requests(world: FakeWorld, tmp_path: Path, backend_status: int) -> None:
    """It is never asked for anything, not even for metrics."""
    world.backend_status = backend_status
    _run(tmp_path, observability_password="secret")  # noqa: S106

    backend = httpx.URL(Config.api_url)
    requests = [request for request in world.requests if (request.url.host, request.url.port) == (backend.host, backend.port)]
    assert [request.method for request in requests] == ["PUT", "PUT"]


def test__second_run_only_submits_changes(world: FakeWorld, tmp_path: Path) -> None:
    """Unchanged Vorgänge are skipped, unless everything is requested."""
    _run(tmp_path)
    assert world.pop_submitted() == ["V-1", "V-2"]

    stats = _run(tmp_path)
    assert world.pop_submitted() == []
    assert stats.get(VorgangCounter.UNCHANGED) == stats.get(VorgangCounter.TOTAL) == 2

    world.vorgaenge[1]["unterlagen"].insert(0, raw_lesung("I. Lesung", "2", "12.11.2026"))
    _run(tmp_path)
    assert world.pop_submitted() == ["V-2"]

    _run(tmp_path, full=True)
    assert world.pop_submitted() == ["V-1", "V-2"]


def test__incomplete_vorgang_is_submitted_again(world: FakeWorld, tmp_path: Path) -> None:
    """A PDF that could not be downloaded is tried again in the next run."""
    world.vorgaenge[1]["unterlagen"].insert(0, raw_lesung("I. Lesung", "2", "12.11.2026"))
    world.missing_pdfs = {"p20-2-wp.pdf"}
    _run(tmp_path)
    assert world.pop_submitted() == ["V-1", "V-2"]

    world.missing_pdfs = set()
    _run(tmp_path)
    assert world.pop_submitted() == ["V-2"]

    _run(tmp_path)
    assert world.pop_submitted() == []


def test__rejected_vorgang_is_submitted_again(world: FakeWorld, tmp_path: Path) -> None:
    """Only accepted Vorgänge are remembered."""
    world.backend_status = 409
    _run(tmp_path)
    world.backend_status = 201
    world.pop_submitted()

    _run(tmp_path)

    assert world.pop_submitted() == ["V-1", "V-2"]


def test__other_backend_has_its_own_state(world: FakeWorld, tmp_path: Path) -> None:
    """What the local backend knows says nothing about staging."""
    _run(tmp_path)
    world.pop_submitted()

    _run(tmp_path, api_url="https://staging.api.pazufa.de")

    assert world.pop_submitted() == ["V-1", "V-2"]


def test__without_token_everything_is_built_but_nothing_submitted(world: FakeWorld, tmp_path: Path) -> None:
    """Useful to inspect the result, so the state is neither used nor changed."""
    _run(tmp_path)
    world.pop_submitted()

    _run(tmp_path, api_token=None, debug=True, debug_dir=tmp_path / "debug")

    assert world.pop_submitted() == []
    assert sorted(file.name for file in (tmp_path / "debug").glob("*/*")) == ["V-1.json", "V-2.json"]


def test__corrections_only_apply_to_their_wahlperiode(world: FakeWorld, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A new correction leads to processing the affected Vorgang again, but only in a run of its Wahlperiode."""
    world.vorgaenge[1]["unterlagen"].insert(0, raw_lesung("I. Lesung", "2", "12.11.2026", id_="D-3"))
    for wahlperiode in (19, 20):
        _run(tmp_path, wahlperiode=wahlperiode)

    world.pop_submitted()
    monkeypatch.setitem(CORRECTIONS, 19, (DropPosition(vorgang_id="V-2", position_id="D-3", reason="Test"),))

    assert _run(tmp_path, wahlperiode=20).get(VorgangCounter.CORRECTED) == 0
    assert world.pop_submitted() == []

    assert _run(tmp_path, wahlperiode=19).get(VorgangCounter.CORRECTED) == 1
    assert world.pop_submitted() == ["V-2"]


def test__vanished_vorgang_is_reported(world: FakeWorld, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """We do not delete anything at the backend, but somebody should have a look."""
    _run(tmp_path)
    world.vorgaenge.pop()

    stats = _run(tmp_path)

    assert stats.get(VorgangCounter.VANISHED) == 1
    assert "[V-2]" in caplog.text


def test__failing_api_does_not_change_the_state(world: FakeWorld, tmp_path: Path) -> None:
    """Nothing is submitted or reported as vanished, and the next run continues as usual."""
    _run(tmp_path)
    world.pop_submitted()

    world.api_status = 403
    with pytest.raises(PardokApiError):
        _run(tmp_path)

    world.api_status = 200
    assert _run(tmp_path).get(VorgangCounter.UNCHANGED) == 2
    assert world.pop_submitted() == []


@pytest.fixture
def pushed(monkeypatch: pytest.MonkeyPatch) -> list[CollectorRegistry]:
    """Collect the metrics instead of pushing them."""
    pushed = []
    monkeypatch.setattr(pazufa_metrics_client, "push_to_gateway", lambda *_, registry, **__: pushed.append(registry))
    return pushed


def _get_found(registry: CollectorRegistry) -> dict[str, float | None]:
    name = "pazufa_scraper_entities_found"
    return {state: registry.get_sample_value(name, {"entity": "procedure", "state": state}) for state in ("new", "changed", "retried", "cached", "")}


def test__metrics_are_pushed_after_a_complete_run(world: FakeWorld, tmp_path: Path, pushed: list[CollectorRegistry]) -> None:
    """The state tells which Vorgänge are new, changed or unchanged."""
    _run(tmp_path, observability_password="secret")  # noqa: S106
    world.vorgaenge[1]["unterlagen"].insert(0, raw_lesung("I. Lesung", "2", "12.11.2026"))
    _run(tmp_path, observability_password="secret")  # noqa: S106
    _run(tmp_path, observability_password="secret", full=True)  # noqa: S106

    assert [_get_found(registry) for registry in pushed] == [
        {"new": 2, "changed": 0, "retried": 0, "cached": 0, "": 0},
        {"new": 0, "changed": 1, "retried": 0, "cached": 1, "": 0},
        {"new": 0, "changed": 0, "retried": 0, "cached": 0, "": 2},
    ]
    assert all(registry.get_sample_value("pazufa_scraper_last_success_timestamp_seconds") for registry in pushed)


def _get_states(stats: Stats) -> dict[str, int]:
    counters = (VorgangCounter.NEW, VorgangCounter.CHANGED, VorgangCounter.RETRIED, VorgangCounter.UNCHANGED)
    return {counter.name: stats.get(counter) for counter in counters if stats.get(counter)}


@pytest.mark.parametrize("problem", ["rejected", "missing_pdf", "dropped"])
def test__failed_vorgang_is_retried_until_it_succeeds(world: FakeWorld, tmp_path: Path, problem: str) -> None:
    """It is only new once, and what we remember about failures does not change what is submitted."""
    world.vorgaenge = [raw_vorgang(raw_entwurf(nummer="0001"), raw_lesung("I. Lesung", "2", "12.11.2026"), id_="V-1")]
    if problem == "rejected":
        world.backend_status = 409

    else:
        world.missing_pdfs = {"p20-2-wp.pdf"} if problem == "missing_pdf" else {"p20-2-wp.pdf", "p20-3-wp.pdf", "d20-0001.pdf"}

    assert _get_states(_run(tmp_path)) == {"NEW": 1}
    assert _get_states(_run(tmp_path)) == {"RETRIED": 1}

    world.vorgaenge[0]["unterlagen"].append(raw_lesung("II. Lesung", "3", "26.11.2026"))
    assert _get_states(_run(tmp_path)) == {"CHANGED": 1}
    assert _get_states(_run(tmp_path)) == {"RETRIED": 1}
    assert len(world.pop_submitted()) == (0 if problem == "dropped" else 4)

    world.backend_status, world.missing_pdfs = 201, set()
    assert _get_states(_run(tmp_path)) == {"RETRIED": 1}
    assert _get_states(_run(tmp_path)) == {"UNCHANGED": 1}
    assert _get_states(_run(tmp_path, full=True)) == {}
    assert world.pop_submitted() == ["V-1", "V-1"]


def test__failed_vorgang_is_not_reported_as_vanished(world: FakeWorld, tmp_path: Path) -> None:
    """The backend never accepted it, so there is nothing to clean up."""
    world.backend_status = 409
    _run(tmp_path)
    world.vorgaenge.pop()

    assert _run(tmp_path).get(VorgangCounter.VANISHED) == 0


@pytest.mark.usefixtures("world")
def test__aborted_run_is_no_attempt(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Vorgänge that were not finished are still new in the next run."""

    async def _process(*_: Any, **__: Any) -> None:  # noqa: ANN401
        raise KeyboardInterrupt

    with monkeypatch.context() as context:
        context.setattr(run.Pipeline, "process", _process)
        with pytest.raises(KeyboardInterrupt):
            _run(tmp_path)

    assert _get_states(_run(tmp_path)) == {"NEW": 2}


def test__new_processing_version_is_no_change(world: FakeWorld, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Everything is submitted again, but PARDOK did not change anything."""
    _run(tmp_path)
    world.pop_submitted()
    monkeypatch.setattr(state, "PROCESSING_VERSION", -1)

    assert _get_states(_run(tmp_path)) == {}
    assert world.pop_submitted() == ["V-1", "V-2"]


@pytest.mark.usefixtures("world")
def test__no_metrics_of_an_aborted_run(tmp_path: Path, pushed: list[CollectorRegistry], monkeypatch: pytest.MonkeyPatch) -> None:
    """The time of the last success must get old."""

    async def _process_vorgaenge(**_: Any) -> None:  # noqa: ANN401
        raise RuntimeError

    monkeypatch.setattr(run, "process_vorgaenge", _process_vorgaenge)
    with pytest.raises(RuntimeError):
        _run(tmp_path, observability_password="secret")  # noqa: S106

    assert pushed == []


def test__debug_logs__do_not_contain_secrets(world: FakeWorld, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """They describe every step of a Vorgang."""
    world.missing_pdfs = {"d20-0002.pdf"}
    with caplog.at_level(logging.DEBUG):
        _run(tmp_path, pardok_api_key="pardok-secret", api_token="api-secret", observability_password=None)  # noqa: S106
        _run(tmp_path, pardok_api_key="pardok-secret", api_token="api-secret")  # noqa: S106

    for expected in (
        "[V-1]: New",
        "[V-1 - D-1]: Got status 200 and",
        "[V-1 - D-1]: Extracted",
        "[V-1 - D-1]: Station 1 is parl-initiativ (Plenum) from 'Antrag (Gesetzentwurf)' with 1 documents.",
        "[V-1]: Backend answered PUT with status 201",
        "[V-1]: Remembered as accepted.",
        "[V-1]: Unchanged",
        "[V-2 - D-2]: Got status 404",
        "[V-2 - D-2]: Left out 'Antrag (Gesetzentwurf)', its date, PDF or text is missing.",
    ):
        assert expected in caplog.text

    assert "-secret" not in caplog.text


def test__main(monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture) -> None:
    """Arguments are passed on, and problems lead to an exit code and a message."""
    configs = []

    async def _run(config: Config) -> Stats:
        configs.append(config)
        return Stats()

    monkeypatch.setattr(__main__, "run", _run)
    monkeypatch.setenv("PAZUFA_PARDOK_API_KEY", "key")

    with caplog.at_level(logging.INFO):
        assert __main__.main(["--wahlperiode", "19", "--full"]) == 0

    assert (configs[0].wahlperiode, configs[0].full) == (19, True)

    monkeypatch.delenv("PAZUFA_PARDOK_API_KEY")
    assert __main__.main([]) == 1
    assert "PAZUFA_PARDOK_API_KEY is not set" in caplog.text


@pytest.mark.parametrize("api_status", [308, 403, 404])
def test__main__pardok_api_fails(
    world: FakeWorld,
    tmp_path: Path,
    pushed: list[CollectorRegistry],
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    api_status: int,
) -> None:
    """The run has its own exit code. Log and metrics tell that nothing was processed, and the time of the last success does not change."""
    world.api_status = api_status
    added: list[CollectorRegistry] = []
    monkeypatch.setattr(metrics, "pushadd_to_gateway", lambda *_, registry, **__: added.append(registry))
    config = Config(pardok_api_key="key", api_token="token", cache_dir=tmp_path, observability_username="user", observability_password="secret")  # noqa: S106

    with caplog.at_level(logging.INFO):
        assert __main__._run(config=config) == 69

    (record,) = [record for record in caplog.records if record.levelno >= logging.WARNING]
    assert record.message.startswith("Nothing was processed, the next run tries again. PARDOK API request for VorgangDocument failed: ")
    assert record.exc_info is None
    assert (world.submitted, pushed) == ([], [])

    (registry,) = added
    assert set(_get_found(registry).values()) == {0}
    assert registry.get_sample_value("pazufa_scraper_runtime_seconds", {"entity": ""}) is not None
    assert registry.get_sample_value("pazufa_scraper_last_success_timestamp_seconds") is None
