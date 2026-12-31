from collections.abc import Iterator
from typing import ClassVar, Self

from pazufa_corelib.llm import KURZTITEL_PROMPT, KurztitelResult

from pazufa_scraper_be.cache import Cache, Key
from pazufa_scraper_be.pardok import GesetzVorgang, Pdf, Position
from pazufa_scraper_be.pipeline.stats import SHORT_TITEL_COUNTERS, LLMTaskCounters
from pazufa_scraper_be.pipeline.steps._llm_task import CachedLLMTask

_NO_ABSTRACT = "<Leider ist kein Abstract verfügbar. Nutze nur den Titel oben.>"


class CreateShortTitel(CachedLLMTask):
    """Creates a Kurztitel for the documents carrying the Titel of the Vorgang via an LLM."""

    ignore_key: ClassVar[Key] = Key.SHORT_TITEL_IGNORE
    counters: ClassVar[LLMTaskCounters] = SHORT_TITEL_COUNTERS
    task_name: ClassVar[str] = "LLM creation of short title"

    def targets(self: Self, vorgang: GesetzVorgang) -> Iterator[tuple[Position, Pdf]]:
        """Yield the PDFs of the Gesetzentwürfe."""
        for position in vorgang.positionen:
            if position.is_entwurf:
                for pdf in position.pdfs:
                    yield position, pdf

    def is_cached(self: Self, cache: Cache) -> bool:
        """Check whether a short titel exists."""
        return Key.SHORT_TITEL in cache

    async def generate(self: Self, vorgang: GesetzVorgang, position: Position, cache: Cache) -> str:  # noqa: ARG002
        """Create the short titel from the titel."""
        prompt = KURZTITEL_PROMPT.format(titel=vorgang.titel, abstract=_NO_ABSTRACT)
        result = await self._connector.extract(prompt, KurztitelResult)
        return result.kurztitel

    def store(self: Self, cache: Cache, result: str) -> None:
        """Cache the short titel."""
        cache[Key.SHORT_TITEL] = result
