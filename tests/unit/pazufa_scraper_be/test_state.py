from datetime import timedelta
from pathlib import Path

import pytest

from pazufa_scraper_be import state
from pazufa_scraper_be.pardok import Beratungsstand
from pazufa_scraper_be.state import Entry, FailedAttempts, State, create_entry, describe_changes, get_state_dir
from tests.unit.pazufa_scraper_be.helpers import make_vorgang, raw_entwurf, raw_lesung

ENTWURF = raw_entwurf(id_="D-1")
LESUNG = raw_lesung("I. Lesung", "2", "12.11.2026", id_="D-2")
ENTRY = Entry(fingerprint="abc", processing_version=1, llm_model=None)


def test__create_entry__changes_with_everything_relevant(monkeypatch: pytest.MonkeyPatch) -> None:
    """A new document, an update of a document, an outcome, another LLM and new code all lead to a new entry."""
    vorgang = make_vorgang(ENTWURF, LESUNG)
    updated_lesung = LESUNG | {"aktualisiert": [{"D": "2026 12 24", "T": "09:31:20"}]}
    entries = [
        create_entry(vorgang=vorgang, llm_model=None),
        create_entry(vorgang=vorgang, llm_model="a"),
        create_entry(vorgang=make_vorgang(ENTWURF), llm_model=None),
        create_entry(vorgang=make_vorgang(ENTWURF, updated_lesung), llm_model=None),
        create_entry(vorgang=make_vorgang(ENTWURF, LESUNG, beratungsstaende={"D-2": Beratungsstand.Angenommen}), llm_model=None),
    ]
    monkeypatch.setattr(state, "PROCESSING_VERSION", -1)
    entries.append(create_entry(vorgang=vorgang, llm_model=None))

    assert len({entry.model_dump_json() for entry in entries}) == len(entries)


def test__describe_changes() -> None:
    """The log tells why a Vorgang is processed again."""
    current = Entry(fingerprint="new", processing_version=2, llm_model="a")

    assert describe_changes(known=ENTRY, current=ENTRY) == ""
    assert describe_changes(known=ENTRY, current=current) == "data of PARDOK, processing version 1 -> 2, LLM model None -> a"


def test__state__is_persistent(tmp_path: Path) -> None:
    """The next run knows what was accepted."""
    directory = tmp_path / "new" / "20"
    State(directory=directory).update(id_="V-1", entry=ENTRY)

    loaded = State(directory=directory)

    assert loaded.ids == {"V-1"}
    assert loaded.get_known_entry(id_="V-1") == ENTRY
    assert loaded.is_up_to_date(id_="V-1", entry=ENTRY)
    assert not loaded.is_up_to_date(id_="V-1", entry=ENTRY.model_copy(update={"fingerprint": "other"}))
    assert not loaded.is_up_to_date(id_="V-2", entry=ENTRY)
    assert loaded.get_known_entry(id_="V-2") is None


def test__state__expires(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Unchanged Vorgänge are processed again after some time, because a PDF could have been replaced. They are still known."""
    monkeypatch.setattr(state, "MAX_AGE", timedelta(microseconds=1))
    expired = State(directory=tmp_path / "20")
    expired.update(id_="V-1", entry=ENTRY)

    assert not expired.is_up_to_date(id_="V-1", entry=ENTRY)
    assert expired.get_known_entry(id_="V-1") == ENTRY
    assert expired.ids == {"V-1"}


@pytest.mark.parametrize("file_name", ["V-1.json", ".V-1.metadata"])
@pytest.mark.parametrize("content", ["", "{broken", "{}", None])
def test__state__ignores_broken_entry(tmp_path: Path, file_name: str, content: str | None) -> None:
    """An aborted run can leave an incomplete entry. The Vorgang is processed again, and the others are not affected."""
    broken = State(directory=tmp_path / "20")
    broken.update(id_="V-1", entry=ENTRY)
    broken.update(id_="V-2", entry=ENTRY)
    file = tmp_path / "20" / file_name
    if content is None:
        file.unlink()

    else:
        file.write_text(content)

    assert not broken.is_up_to_date(id_="V-1", entry=ENTRY)
    assert broken.is_up_to_date(id_="V-2", entry=ENTRY)

    broken.update(id_="V-1", entry=ENTRY)
    assert broken.is_up_to_date(id_="V-1", entry=ENTRY)


def test__failed_attempts__are_independent_of_the_state(tmp_path: Path) -> None:
    """They are only used to count, so they say nothing about what the backend knows."""
    directory = tmp_path / "20"
    State(directory=directory).failed_attempts.add(id_="V-1", fingerprint="abc")

    loaded = State(directory=directory)

    assert loaded.failed_attempts.get_fingerprint(id_="V-1") == "abc"
    assert loaded.ids == set()
    assert loaded.get_known_entry(id_="V-1") is None
    assert not loaded.is_up_to_date(id_="V-1", entry=ENTRY)

    loaded.failed_attempts.remove(id_="V-1")
    loaded.failed_attempts.remove(id_="V-1")
    assert loaded.failed_attempts.get_fingerprint(id_="V-1") is None


def test__failed_attempts__never_raise(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """Wrong numbers are better than an aborted run."""
    directory = tmp_path / "failed_attempts"
    directory.write_text("not a directory")
    attempts = FailedAttempts(directory=directory)

    attempts.add(id_="V-1", fingerprint="abc")
    attempts.remove(id_="V-1")

    assert attempts.get_fingerprint(id_="V-1") is None
    assert len(caplog.records) == 3


def test__get_state_dir__differs_per_backend(tmp_path: Path) -> None:
    """Every backend knows different Vorgänge."""
    assert get_state_dir(state_dir=tmp_path, api_url="http://localhost:8080", wahlperiode=20) == tmp_path / "localhost_8080" / "20"
    assert get_state_dir(state_dir=tmp_path, api_url="https://api.pazufa.de/v2", wahlperiode=20) == tmp_path / "api.pazufa.de" / "20"
