import logging
from collections.abc import Iterator
from typing import ClassVar, Self

from pazufa_scraper_be.cache import Cache, Key
from pazufa_scraper_be.pardok import DokArt, GesetzVorgang, Pdf, Position
from pazufa_scraper_be.pipeline.stats import SUMMARY_COUNTERS, LLMCounter, LLMTaskCounters
from pazufa_scraper_be.pipeline.steps._llm_task import CachedLLMTask

logger = logging.getLogger(__name__)


class SummarizeText(CachedLLMTask):
    """Summarizes extracted text via an LLM, except for Protokolle."""

    ignore_key: ClassVar[Key] = Key.SUMMARY_IGNORE
    counters: ClassVar[LLMTaskCounters] = SUMMARY_COUNTERS
    task_name: ClassVar[str] = "LLM summarization"

    def targets(self: Self, vorgang: GesetzVorgang) -> Iterator[tuple[Position, Pdf]]:
        """Yield all PDFs except for Protokolle.

        Several Vorgänge share a Protokoll, but the backend only stores one summary per document. So it would be about the wrong one for most of them.
        """
        for position in vorgang.positionen:
            if not position.is_protokoll:
                for pdf in position.pdfs:
                    yield position, pdf

    def has_input(self: Self, cache: Cache) -> bool:
        """Check whether extracted text exists."""
        return Key.TEXT in cache

    def is_cached(self: Self, cache: Cache) -> bool:
        """Check whether a summary of the configured model exists."""
        return cache.exist_model_specific_summary(llm_model_name=self._model_name)

    def on_cache_hit(self: Self, cache: Cache) -> None:
        """Link the existing model specific summary."""
        cache.link_model_specific_summary_file(llm_model_name=self._model_name)

    def store(self: Self, cache: Cache, result: str) -> None:
        """Store and link the model specific summary."""
        cache.set_model_specific_summary(llm_model_name=self._model_name, summary=result)
        cache.link_model_specific_summary_file(llm_model_name=self._model_name)

    async def generate(self: Self, vorgang: GesetzVorgang, position: Position, cache: Cache) -> str:
        """Summarize the extracted text, dispatching by kind of document."""
        text = cache.get_text(Key.TEXT)

        self._stats.increment(LLMCounter.summarize_art(position.art.label.lower()))

        logger.debug("[%s - %s]: Summarizing %d characters.", vorgang.id, position.id, len(text))
        if position.art == DokArt.GVBl:
            return await self._connector.summarize_gesetzentwurf(titel=vorgang.titel, text=text)

        return await self._connector.summarize_dokument(titel=vorgang.titel, text=text)
