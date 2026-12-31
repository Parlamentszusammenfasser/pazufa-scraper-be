import logging
import time
from abc import ABC, abstractmethod
from collections.abc import Iterator
from datetime import timedelta
from enum import StrEnum
from typing import ClassVar, Self

from pazufa_corelib.llm import LLMConnector, LLMConnectorError, LLMProviderError, LLMQuotaExceededError, LLMRateLimitError, LLMTemporaryProviderError

from pazufa_scraper_be.cache import Cache, DokumentCaches, Key
from pazufa_scraper_be.pardok import GesetzVorgang, Pdf, Position
from pazufa_scraper_be.pipeline.base import Item
from pazufa_scraper_be.pipeline.stats import LLMTaskCounters, Stats, StatsCounter

logger = logging.getLogger(__name__)


class IgnoreStatus(StrEnum):
    """Possible states of a cache ignore marker."""

    ACTIVE = "active"
    EXPIRED = "expired"
    ABSENT = "absent"


def resolve_ignore(cache: Cache, ignore_key: Key) -> IgnoreStatus:
    """Check ignore marker state; deletes entry if expired (side effect)."""
    if ignore_key not in cache:
        return IgnoreStatus.ABSENT

    if cache.is_expired(ignore_key):
        cache.delete_entry(ignore_key)
        return IgnoreStatus.EXPIRED

    return IgnoreStatus.ACTIVE


def set_llm_error_ignore(cache: Cache, ignore_key: Key, error: LLMConnectorError) -> None:
    """Set cache ignore marker with TTL based on LLM error type; unknown errors are ignored permanently."""
    if isinstance(error, LLMTemporaryProviderError):
        cache.set_text(key=ignore_key, value=repr(error), ttl=timedelta(hours=12))

    elif isinstance(error, LLMQuotaExceededError):
        cache.set_text(key=ignore_key, value=repr(error), ttl=timedelta(hours=6))

    elif isinstance(error, LLMRateLimitError):
        cache.set_text(key=ignore_key, value=repr(error), ttl=timedelta(hours=1))

    else:
        cache[ignore_key] = repr(error)


def error_counter(counters: LLMTaskCounters, error: LLMConnectorError) -> StatsCounter:
    """Return the counter matching the given LLM error."""
    match error:
        case LLMTemporaryProviderError():
            return counters.failed_temporary

        case LLMQuotaExceededError():
            return counters.failed_quota

        case LLMRateLimitError():
            return counters.failed_rate_limit

        case LLMProviderError():
            return counters.failed_provider

        case _:
            return counters.failed_validation


class CachedLLMTask(ABC):
    """Base for steps generating one cached LLM result per PDF.

    Handles ignore markers, cache lookup, stats, and LLM error handling. Subclasses define what to
    process (``targets``), how to generate (``generate``), and how to store the result (``store``).
    """

    ignore_key: ClassVar[Key]
    counters: ClassVar[LLMTaskCounters]
    task_name: ClassVar[str]

    def __init__(self: Self, caches: DokumentCaches, connector: LLMConnector, model_name: str, stats: Stats) -> None:
        """Initialize the step."""
        self._caches = caches
        self._connector = connector
        self._model_name = model_name
        self._stats = stats

    @abstractmethod
    def targets(self: Self, vorgang: GesetzVorgang) -> Iterator[tuple[Position, Pdf]]:
        """Yield the PDFs to process, together with the Position referring to them."""

    def has_input(self: Self, cache: Cache) -> bool:  # noqa: ARG002
        """Return whether the cache holds the input required for generation."""
        return True

    @abstractmethod
    def is_cached(self: Self, cache: Cache) -> bool:
        """Return whether a result already exists."""

    def on_cache_hit(self: Self, cache: Cache) -> None:  # noqa: B027
        """Hook called when a cached result exists."""

    @abstractmethod
    async def generate(self: Self, vorgang: GesetzVorgang, position: Position, cache: Cache) -> str:
        """Generate the result via the LLM.

        Raises:
            LLMConnectorError: If the LLM call fails.
        """

    @abstractmethod
    def store(self: Self, cache: Cache, result: str) -> None:
        """Store a non-empty result in the cache."""

    async def process(self: Self, item: Item) -> None:
        """Process all targets of the Vorgang."""
        for position, pdf in self.targets(vorgang=item.source):
            cache = self._caches.get(art=position.art, pdf=pdf)
            if problem := await self._process_target(vorgang=item.source, position=position, cache=cache):
                item.problems.append(problem)

    def _is_ignored(self: Self, cache: Cache) -> bool:
        match resolve_ignore(cache=cache, ignore_key=self.ignore_key):
            case IgnoreStatus.EXPIRED:
                self._stats.increment(self.counters.reset_temporary_ignore)
                return False

            case IgnoreStatus.ACTIVE:
                self._stats.increment(self.counters.ignore)
                return True

            case IgnoreStatus.ABSENT:
                return False

    def _get_temporary_problem(self: Self, cache: Cache) -> str | None:
        """Return a problem if the ignore marker expires, i.e. if it is worth trying again later."""
        if cache.get_metadata(self.ignore_key).expires_at is None:
            return None

        return f"{self.task_name} is postponed: {cache.get_text(self.ignore_key)}"

    async def _process_target(self: Self, vorgang: GesetzVorgang, position: Position, cache: Cache) -> str | None:
        """Make sure that there is a result and return a description of the problem if that failed temporarily."""
        log_prefix = f"[{vorgang.id} - {position.id}]: {self.task_name}"
        if not self.has_input(cache=cache):
            logger.debug("%s skipped, there is no text: %s", log_prefix, cache.name)
            return None

        if self.is_cached(cache=cache):
            self._stats.increment(self.counters.cache_hit)
            logger.debug("%s is cached: %s", log_prefix, cache.name)
            self.on_cache_hit(cache=cache)
            return None

        if self._is_ignored(cache=cache):
            if logger.isEnabledFor(logging.DEBUG):
                expires_at = cache.get_metadata(self.ignore_key).expires_at or "forever"
                logger.debug("%s skipped until %s because of an earlier result: %s", log_prefix, expires_at, cache.get_text(self.ignore_key))

            return self._get_temporary_problem(cache=cache)

        return await self._generate_and_store(vorgang=vorgang, position=position, cache=cache, log_prefix=log_prefix)

    async def _generate_and_store(self: Self, vorgang: GesetzVorgang, position: Position, cache: Cache, log_prefix: str) -> str | None:
        self._stats.increment(self.counters.cache_miss)
        self._stats.increment(self.counters.total)
        logger.debug("%s with %s: %s", log_prefix, self._model_name, cache.name)
        started = time.monotonic()
        prompt_tokens, completion_tokens = self._connector.prompt_tokens, self._connector.completion_tokens

        try:
            result = await self.generate(vorgang=vorgang, position=position, cache=cache)

        except LLMConnectorError as error:
            self._stats.increment(error_counter(counters=self.counters, error=error))
            msg = f"{log_prefix} failed: {error!r}"
            logger.warning(msg)
            set_llm_error_ignore(cache=cache, ignore_key=self.ignore_key, error=error)
            return self._get_temporary_problem(cache=cache)

        if not result.strip():
            self._stats.increment(self.counters.failed_empty)
            msg = f"{log_prefix} returned an empty result."
            logger.warning(msg)
            return f"{self.task_name} returned an empty result."

        self._stats.increment(self.counters.done)
        logger.debug(
            "%s took %.1fs, %d prompt and %d completion tokens, and returned %d characters.",
            log_prefix,
            time.monotonic() - started,
            self._connector.prompt_tokens - prompt_tokens,
            self._connector.completion_tokens - completion_tokens,
            len(result),
        )
        self.store(cache=cache, result=result)
        return None
