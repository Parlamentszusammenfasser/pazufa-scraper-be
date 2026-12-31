import logging
from collections import Counter
from dataclasses import dataclass
from enum import StrEnum
from typing import Self

logger = logging.getLogger(__name__)


_VORGANG = "Vorgang"
_VORGANG_DROP = _VORGANG + "/drop"
_VORGANG_SUBMIT = _VORGANG + "/submit"


class StatsCounter(StrEnum):
    """Counters tracking the lifecycle of the entire scraping."""


class Stats:
    """Counts what happened during a run and collects notices, i.e. things somebody should have a look at."""

    def __init__(self: Self) -> None:
        """Start with all counters at zero."""
        self._counter: Counter[str] = Counter()
        self.notices: list[str] = []

    def increment(self: Self, counter: StatsCounter | str, by: int = 1) -> None:
        """Increment a counter."""
        self._counter[str(counter)] += by

    def add_notice(self: Self, text: str) -> None:
        """Log a notice and remember it."""
        logger.warning(text)
        self.notices.append(text)

    def get(self: Self, counter: StatsCounter | str) -> int:
        """Return the value of a counter."""
        return self._counter[str(counter)]

    def get_by_status_code(self: Self, counter: StatsCounter) -> dict[str, int]:
        """Return the values of a counter that is split by status code, e.g. ``VorgangCounter.SUBMIT_REJECTED``."""
        prefix = f"{counter}/"
        return {key.removeprefix(prefix): count for key, count in self.as_dict().items() if key.startswith(prefix)}

    def as_dict(self: Self) -> dict[str, int]:
        """Return all used counters, sorted by name."""
        return dict(sorted(self._counter.items()))


class VorgangCounter(StatsCounter):
    """Counters tracking the lifecycle of a ``GesetzVorgang`` item."""

    TOTAL = _VORGANG + "/total"

    # Only counted if we know what was submitted before, i.e. if we submit.
    NEW = _VORGANG + "/new"
    CHANGED = _VORGANG + "/changed"
    RETRIED = _VORGANG + "/retried"

    CORRECTED = _VORGANG + "/corrected"
    UNCHANGED = _VORGANG + "/unchanged"
    INCOMPLETE = _VORGANG + "/incomplete"
    VANISHED = _VORGANG + "/vanished"

    DROP_INCORRECT = _VORGANG_DROP + "/incorrect"
    DROP_NO_STATIONS = _VORGANG_DROP + "/no_stations"
    DROP_UNEXPECTED_ERROR = _VORGANG_DROP + "/unexpected_error"

    SUBMIT_ATTEMPT = _VORGANG_SUBMIT + "/attempt"
    SUBMIT_ACCEPTED = _VORGANG_SUBMIT + "/accepted"

    # Both are split by status code. Pending ones are in the grace period, so PARDOK will probably complete the data.
    SUBMIT_PENDING = _VORGANG_SUBMIT + "/pending"
    SUBMIT_REJECTED = _VORGANG_SUBMIT + "/rejected"

    def with_status_code(self: Self, status_code: int) -> str:
        """Return the name of the counter for a status code."""
        return f"{self}/{int(status_code)}"


_DOK = "Dokument"
_DOK_CACHE = _DOK + "/cache"
_DOK_DOWNLOAD = _DOK + "/download"
_DOK_DOWNLOAD_FAILED = _DOK_DOWNLOAD + "/failed"


class DokumentCounter(StatsCounter):
    """Counters for document download and cache operations."""

    NOT_PUBLISHED = _DOK + "/not_published"
    HELD_BACK = _DOK + "/held_back"
    LEFT_OUT = _DOK + "/left_out"
    FOUND_UNLINKED = _DOK + "/found_unlinked"

    CACHE_HIT = _DOK_CACHE + "/hit"
    CACHE_RESET = _DOK_CACHE + "/reset"
    CACHE_MISS = _DOK_CACHE + "/miss"

    DOWNLOAD_DONE = _DOK_DOWNLOAD + "/done"

    DOWNLOAD_FAILED_CONNECTION = _DOK_DOWNLOAD_FAILED + "/connection"
    DOWNLOAD_FAILED_INCORRECT_STATUS = _DOK_DOWNLOAD_FAILED + "/incorrect_status"
    DOWNLOAD_FAILED_NOT_FOUND = _DOK_DOWNLOAD_FAILED + "/not_found"


_TEXT = "Text"
_TEXT_CACHE = _TEXT + "/cache"
_TEXT_EXTRACT = _TEXT + "/extract"
_TEXT_EXTRACT_FAILED = _TEXT_EXTRACT + "/failed"


class TextCounter(StatsCounter):
    """Counters for PDF text extraction operations."""

    CACHE_HIT = _TEXT_CACHE + "/hit"
    CACHE_MISS = _TEXT_CACHE + "/miss"

    EXTRACT_DONE = _TEXT_EXTRACT + "/done"

    EXTRACT_FAILED_BROKEN_PDF = _TEXT_EXTRACT_FAILED + "/broken_pdf"
    EXTRACT_FAILED_EMPTY_TEXT = _TEXT_EXTRACT_FAILED + "/empty_text"
    EXTRACT_FAILED_NOT_PLAIN_TEXT = _TEXT_EXTRACT_FAILED + "/not_plain_text"


_SUMMARY = "Summary"
_SUMMARY_CACHE = _SUMMARY + "/cache"


class SummaryCounter(StatsCounter):
    """Counters for LLM summary cache operations."""

    CACHE_HIT = _SUMMARY_CACHE + "/hit"
    CACHE_MISS = _SUMMARY_CACHE + "/miss"
    IGNORE = _SUMMARY + "/ignore"
    RESET_TEMPORARY_IGNORE = _SUMMARY + "/reset_temporary_ignore"


_SHORT_TITEL = "ShortTitel"
_SHORT_TITEL_CACHE = _SHORT_TITEL + "/cache"


class ShortTitelCounter(StatsCounter):
    """Counters for LLM short titel cache operations."""

    CACHE_HIT = _SHORT_TITEL_CACHE + "/hit"
    CACHE_MISS = _SHORT_TITEL_CACHE + "/miss"
    IGNORE = _SHORT_TITEL + "/ignore"
    RESET_TEMPORARY_IGNORE = _SHORT_TITEL + "/reset_temporary_ignore"


_LLM = "LLM"
_LLM_SUMMARIZE = _LLM + "/summarize"
_LLM_SUMMARIZE_FAILED = _LLM_SUMMARIZE + "/failed"
_LLM_SHORT_TITEL = _LLM + "/short_titel"
_LLM_SHORT_TITEL_FAILED = _LLM_SHORT_TITEL + "/failed"


class LLMCounter(StatsCounter):
    """Counters for LLM summarization operations."""

    SUMMARIZE_TOTAL = _LLM_SUMMARIZE + "/total"
    SUMMARIZE_DONE = _LLM_SUMMARIZE + "/done"
    SUMMARIZE_FAILED_PROVIDER = _LLM_SUMMARIZE_FAILED + "/provider"
    SUMMARIZE_FAILED_TEMPORARY = _LLM_SUMMARIZE_FAILED + "/temporary"
    SUMMARIZE_FAILED_QUOTA = _LLM_SUMMARIZE_FAILED + "/quota"
    SUMMARIZE_FAILED_RATE_LIMIT = _LLM_SUMMARIZE_FAILED + "/rate_limit"
    SUMMARIZE_FAILED_EMPTY_SUMMARY = _LLM_SUMMARIZE_FAILED + "/empty_summary"
    SUMMARIZE_FAILED_NOT_PLAIN_TEXT = _LLM_SUMMARIZE_FAILED + "/not_plain_text"
    SUMMARIZE_FAILED_VALIDATION = _LLM_SUMMARIZE_FAILED + "/validation"

    SHORT_TITEL_FAILED_PROVIDER = _LLM_SHORT_TITEL_FAILED + "/provider"
    SHORT_TITEL_FAILED_TEMPORARY = _LLM_SHORT_TITEL_FAILED + "/temporary"
    SHORT_TITEL_FAILED_QUOTA = _LLM_SHORT_TITEL_FAILED + "/quota"
    SHORT_TITEL_FAILED_RATE_LIMIT = _LLM_SHORT_TITEL_FAILED + "/rate_limit"
    SHORT_TITEL_FAILED_VALIDATION = _LLM_SHORT_TITEL_FAILED + "/validation"
    SHORT_TITEL_FAILED_EMPTY = _LLM_SHORT_TITEL_FAILED + "/empty_short_titel"
    SHORT_TITEL_TOTAL = _LLM_SHORT_TITEL + "/total"
    SHORT_TITEL_DONE = _LLM_SHORT_TITEL + "/done"

    @staticmethod
    def summarize_art(art: str) -> str:
        """Return the counter name for a dispatch-by-document-type LLM call."""
        return f"{_LLM_SUMMARIZE}/{art}"


@dataclass(frozen=True)
class LLMTaskCounters:
    """Bundle of counters used by a cached LLM task pipeline."""

    ignore: StatsCounter
    reset_temporary_ignore: StatsCounter
    cache_hit: StatsCounter
    cache_miss: StatsCounter
    total: StatsCounter
    done: StatsCounter
    failed_provider: StatsCounter
    failed_temporary: StatsCounter
    failed_quota: StatsCounter
    failed_rate_limit: StatsCounter
    failed_validation: StatsCounter
    failed_empty: StatsCounter


SUMMARY_COUNTERS = LLMTaskCounters(
    ignore=SummaryCounter.IGNORE,
    reset_temporary_ignore=SummaryCounter.RESET_TEMPORARY_IGNORE,
    cache_hit=SummaryCounter.CACHE_HIT,
    cache_miss=SummaryCounter.CACHE_MISS,
    total=LLMCounter.SUMMARIZE_TOTAL,
    done=LLMCounter.SUMMARIZE_DONE,
    failed_provider=LLMCounter.SUMMARIZE_FAILED_PROVIDER,
    failed_temporary=LLMCounter.SUMMARIZE_FAILED_TEMPORARY,
    failed_quota=LLMCounter.SUMMARIZE_FAILED_QUOTA,
    failed_rate_limit=LLMCounter.SUMMARIZE_FAILED_RATE_LIMIT,
    failed_validation=LLMCounter.SUMMARIZE_FAILED_VALIDATION,
    failed_empty=LLMCounter.SUMMARIZE_FAILED_EMPTY_SUMMARY,
)

SHORT_TITEL_COUNTERS = LLMTaskCounters(
    ignore=ShortTitelCounter.IGNORE,
    reset_temporary_ignore=ShortTitelCounter.RESET_TEMPORARY_IGNORE,
    cache_hit=ShortTitelCounter.CACHE_HIT,
    cache_miss=ShortTitelCounter.CACHE_MISS,
    total=LLMCounter.SHORT_TITEL_TOTAL,
    done=LLMCounter.SHORT_TITEL_DONE,
    failed_provider=LLMCounter.SHORT_TITEL_FAILED_PROVIDER,
    failed_temporary=LLMCounter.SHORT_TITEL_FAILED_TEMPORARY,
    failed_quota=LLMCounter.SHORT_TITEL_FAILED_QUOTA,
    failed_rate_limit=LLMCounter.SHORT_TITEL_FAILED_RATE_LIMIT,
    failed_validation=LLMCounter.SHORT_TITEL_FAILED_VALIDATION,
    failed_empty=LLMCounter.SHORT_TITEL_FAILED_EMPTY,
)
