"""Remembers which Vorgänge the backend already knows, so only new and changed ones have to be processed."""

import hashlib
import json
import logging
import re
from datetime import timedelta
from pathlib import Path
from typing import Self
from urllib.parse import urlsplit

from pazufa_corelib.cache.errors import CacheError
from pydantic import BaseModel

from pazufa_scraper_be.cache import Cache
from pazufa_scraper_be.constants import DOCUMENT_CHECK_MODIFIED_EVERY_DAYS
from pazufa_scraper_be.pardok import GesetzVorgang

logger = logging.getLogger(__name__)

# Increase if the same input leads to a different result, e.g. because of a new rule. All Vorgänge are processed again then.
PROCESSING_VERSION = 10

# PARDOK can replace a PDF without any trace in the API, so unchanged Vorgänge are processed again from time to time.
MAX_AGE = timedelta(days=DOCUMENT_CHECK_MODIFIED_EVERY_DAYS)


class Entry(BaseModel):
    """Everything that influences the result of processing a Vorgang, except for the content of the PDFs."""

    fingerprint: str
    processing_version: int
    llm_model: str | None


def create_entry(vorgang: GesetzVorgang, llm_model: str | None) -> Entry:
    """Create the entry to compare with the state and to remember if the backend accepts the Vorgang.

    Args:
        vorgang: Vorgang as delivered by PARDOK.
        llm_model: Name of the LLM, or None if none is used.
    """
    content = json.dumps(vorgang.model_dump(mode="json"), sort_keys=True)
    return Entry(fingerprint=hashlib.sha256(content.encode()).hexdigest(), processing_version=PROCESSING_VERSION, llm_model=llm_model)


def describe_changes(known: Entry, current: Entry) -> str:
    """Return what is different, or an empty string if nothing is."""
    changes = {
        "data of PARDOK": known.fingerprint != current.fingerprint,
        f"processing version {known.processing_version} -> {current.processing_version}": known.processing_version != current.processing_version,
        f"LLM model {known.llm_model} -> {current.llm_model}": known.llm_model != current.llm_model,
    }
    return ", ".join(change for change, is_different in changes.items() if is_different)


def get_state_dir(state_dir: Path, api_url: str, wahlperiode: int) -> Path:
    """Return the location of the state. Every backend has its own one, because each knows different Vorgänge."""
    backend = re.sub(r"[^\w.-]", "_", urlsplit(api_url).netloc)
    return state_dir / backend / str(wahlperiode)


class State:
    """All Vorgänge accepted by a backend. Uses a cache with one entry per Vorgang, which expires after ``MAX_AGE``."""

    def __init__(self: Self, directory: Path) -> None:
        """Initialize with the directory containing the entries, it is created if missing."""
        self._cache = Cache(base_dir=directory.parent, name=directory.name)
        self.failed_attempts = FailedAttempts(directory=directory / "failed_attempts")

    @property
    def ids(self: Self) -> set[str]:
        """Ids of all known Vorgänge."""
        return self._cache.keys()

    def is_up_to_date(self: Self, id_: str, entry: Entry) -> bool:
        """Whether the Vorgang did not change since it was accepted, and that is not too long ago."""
        return self.get_known_entry(id_=id_) == entry and not self._cache.is_expired(key=id_)

    def get_known_entry(self: Self, id_: str) -> Entry | None:
        """Return the entry of the Vorgang when it was accepted, or None if that never happened.

        An unreadable entry, e.g. because a run was aborted while writing it, means that the Vorgang is processed again, which is slow but correct.
        """
        if not self._cache.has_entry(key=id_):
            return None

        try:
            return Entry.model_validate(self._cache.get_dict(key=id_, ignore_expiry=True))

        # NOTE: Broken JSON and values that do not fit the model are both a ValueError.
        except CacheError, OSError, ValueError:
            logger.warning("[%s]: Ignoring broken entry of the state.", id_)
            return None

    def update(self: Self, id_: str, entry: Entry) -> None:
        """Remember an accepted Vorgang. Saved immediately, so an aborted run can be continued."""
        self._cache.set_dict(key=id_, value=entry.model_dump(mode="json"), ttl=MAX_AGE)


class FailedAttempts:
    """Fingerprints of Vorgänge whose last attempt did not succeed: rejected, dropped, or accepted with a temporary problem.

    Only used to count. It must never decide whether a Vorgang is processed, and an error must never stop the run.
    """

    def __init__(self: Self, directory: Path) -> None:
        """Initialize with the directory containing the entries. It is created when it is needed."""
        self._directory = directory

    def get_fingerprint(self: Self, id_: str) -> str | None:
        """Return the fingerprint of the failed attempt, or None if there is none."""
        try:
            cache = self._open()
            return cache.get_text(key=id_) if cache.has_entry(key=id_) else None

        except (CacheError, OSError, ValueError) as error:
            logger.warning("[%s]: Could not read the last attempt: %r", id_, error)
            return None

    def add(self: Self, id_: str, fingerprint: str) -> None:
        """Remember a failed attempt. Call it after the attempt, otherwise an aborted run looks like one."""
        try:
            self._open().set_text(key=id_, value=fingerprint)

        except (CacheError, OSError, ValueError) as error:
            logger.warning("[%s]: Could not remember the attempt: %r", id_, error)

    def remove(self: Self, id_: str) -> None:
        """Forget the failed attempt, because the Vorgang succeeded."""
        try:
            cache = self._open()
            if cache.has_entry(key=id_):
                cache.delete_entry(key=id_)

        except (CacheError, OSError, ValueError) as error:
            logger.warning("[%s]: Could not forget the last attempt: %r", id_, error)

    def _open(self: Self) -> Cache:
        return Cache(base_dir=self._directory.parent, name=self._directory.name)
