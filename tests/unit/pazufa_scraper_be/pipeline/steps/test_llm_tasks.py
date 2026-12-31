import asyncio
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock

import pytest
from pazufa_corelib.llm import (
    KurztitelResult,
    LLMConnectorError,
    LLMProviderError,
    LLMQuotaExceededError,
    LLMRateLimitError,
    LLMTemporaryProviderError,
    LLMValidationError,
)

from pazufa_scraper_be.cache import Cache, DokumentCaches, Key
from pazufa_scraper_be.pardok import GesetzVorgang
from pazufa_scraper_be.pipeline import Item, Stats
from pazufa_scraper_be.pipeline.stats import LLMCounter, ShortTitelCounter, SummaryCounter
from pazufa_scraper_be.pipeline.steps import CreateShortTitel, SummarizeText
from pazufa_scraper_be.pipeline.steps._llm_task import CachedLLMTask, set_llm_error_ignore
from tests.unit.pazufa_scraper_be.helpers import TITEL, fill_caches, force_expire, make_vorgang, raw_ausschussberatung, raw_entwurf, raw_gvbl, raw_lesung

MODEL = "provider/test-model"


@pytest.fixture
def connector() -> AsyncMock:
    """Return a fake LLM connector."""
    connector = AsyncMock(prompt_tokens=0, completion_tokens=0)
    connector.summarize_dokument.return_value = "Dokument summary"
    connector.summarize_gesetzentwurf.return_value = "Gesetz summary"
    connector.extract.return_value = KurztitelResult(kurztitel="Kurz")
    return connector


def _run(task: type[CachedLLMTask], caches: DokumentCaches, connector: AsyncMock, stats: Stats, vorgang: GesetzVorgang) -> Item:
    item = Item(source=vorgang)
    asyncio.run(task(caches=caches, connector=connector, model_name=MODEL, stats=stats).process(item=item))
    return item


def _cache(caches: DokumentCaches, vorgang: GesetzVorgang, index: int = 0) -> Cache:
    position = vorgang.positionen[index]
    return caches.get(art=position.art, pdf=position.pdfs[0])


class TestSummarizeText:
    """Tests for SummarizeText."""

    def test_uses_prompt_matching_the_document(self, caches: DokumentCaches, connector: AsyncMock, stats: Stats) -> None:
        """The Gesetz has its own prompt."""
        vorgang = make_vorgang(raw_entwurf(), raw_gvbl("31", "01.12.2026", "05.12.2026"))
        fill_caches(caches=caches, vorgang=vorgang)

        item = _run(SummarizeText, caches=caches, connector=connector, stats=stats, vorgang=vorgang)

        texts = [f"Text of {position.pdfs[0].url}" for position in vorgang.positionen]
        connector.summarize_dokument.assert_awaited_once_with(titel=TITEL, text=texts[0])
        connector.summarize_gesetzentwurf.assert_awaited_once_with(titel=TITEL, text=texts[1])
        assert _cache(caches, vorgang, 1).get_text(Key.SUMMARY) == "Gesetz summary"
        assert stats.get(LLMCounter.SUMMARIZE_DONE) == 2
        assert item.problems == []

    def test_reuses_summary_of_same_model(self, caches: DokumentCaches, connector: AsyncMock, stats: Stats) -> None:
        """The LLM is only asked once, but another model leads to another summary."""
        vorgang = make_vorgang(raw_entwurf())
        fill_caches(caches=caches, vorgang=vorgang)
        cache = _cache(caches, vorgang)
        cache.set_model_specific_summary(llm_model_name="other", summary="other")
        cache.link_model_specific_summary_file(llm_model_name="other")

        for _ in range(2):
            _run(SummarizeText, caches=caches, connector=connector, stats=stats, vorgang=vorgang)

        connector.summarize_dokument.assert_awaited_once()
        assert cache.get_text(Key.SUMMARY) == "Dokument summary"
        assert stats.get(SummaryCounter.CACHE_HIT) == 1

    def test_needs_text(self, caches: DokumentCaches, connector: AsyncMock, stats: Stats) -> None:
        """Without text there is nothing to summarize."""
        item = _run(SummarizeText, caches=caches, connector=connector, stats=stats, vorgang=make_vorgang(raw_entwurf()))

        connector.summarize_dokument.assert_not_called()
        assert item.problems == []

    def test_protokolle_are_not_summarized(self, caches: DokumentCaches, connector: AsyncMock, stats: Stats) -> None:
        """The LLM is not used for them at all."""
        vorgang = make_vorgang(raw_ausschussberatung("Hauptausschuss", "h", "3", "11.11.2026"), raw_lesung("I. Lesung", "2", "12.11.2026"))
        fill_caches(caches=caches, vorgang=vorgang)

        item = _run(SummarizeText, caches=caches, connector=connector, stats=stats, vorgang=vorgang)

        assert connector.mock_calls == []
        assert item.problems == []

    def test_temporary_error_is_retried_after_expiration(self, caches: DokumentCaches, connector: AsyncMock, stats: Stats) -> None:
        """Until then, the Vorgang stays incomplete."""
        connector.summarize_dokument.side_effect = [LLMRateLimitError("slow down"), "Dokument summary"]
        vorgang = make_vorgang(raw_entwurf())
        fill_caches(caches=caches, vorgang=vorgang)

        failed = _run(SummarizeText, caches=caches, connector=connector, stats=stats, vorgang=vorgang)
        ignored = _run(SummarizeText, caches=caches, connector=connector, stats=stats, vorgang=vorgang)
        force_expire(cache=_cache(caches, vorgang), key=Key.SUMMARY_IGNORE)
        succeeded = _run(SummarizeText, caches=caches, connector=connector, stats=stats, vorgang=vorgang)

        assert [len(item.problems) for item in (failed, ignored, succeeded)] == [1, 1, 0]
        assert connector.summarize_dokument.await_count == 2
        assert stats.get(LLMCounter.SUMMARIZE_FAILED_RATE_LIMIT) == stats.get(SummaryCounter.RESET_TEMPORARY_IGNORE) == 1

    def test_empty_result_is_not_stored(self, caches: DokumentCaches, connector: AsyncMock, stats: Stats) -> None:
        """An empty summary is a temporary problem."""
        connector.summarize_dokument.return_value = " "
        vorgang = make_vorgang(raw_entwurf())
        fill_caches(caches=caches, vorgang=vorgang)

        item = _run(SummarizeText, caches=caches, connector=connector, stats=stats, vorgang=vorgang)

        assert len(item.problems) == 1
        assert Key.SUMMARY not in _cache(caches, vorgang)


class TestCreateShortTitel:
    """Tests for CreateShortTitel."""

    def test_only_for_entwurf(self, caches: DokumentCaches, connector: AsyncMock, stats: Stats) -> None:
        """The Titel of the Vorgang is only used for its Gesetzentwurf. Results are cached."""
        vorgang = make_vorgang(raw_entwurf(), raw_lesung("I. Lesung", "2", "12.11.2026"))

        for _ in range(2):
            _run(CreateShortTitel, caches=caches, connector=connector, stats=stats, vorgang=vorgang)

        connector.extract.assert_awaited_once()
        assert TITEL in connector.extract.await_args.args[0]
        assert _cache(caches, vorgang).get_text(Key.SHORT_TITEL) == "Kurz"
        assert Key.SHORT_TITEL not in _cache(caches, vorgang, 1)
        assert stats.get(ShortTitelCounter.CACHE_HIT) == 1


@pytest.mark.parametrize(
    ("error", "expected_hours"),
    [
        (LLMTemporaryProviderError("error"), 12),
        (LLMQuotaExceededError("error"), 6),
        (LLMRateLimitError("error"), 1),
        (LLMProviderError("error"), None),
        (LLMValidationError("error"), None),
    ],
)
def test__set_llm_error_ignore(caches: DokumentCaches, error: LLMConnectorError, expected_hours: int | None) -> None:
    """The time until the next attempt depends on the kind of error. Unknown ones are not retried."""
    cache = _cache(caches, make_vorgang(raw_entwurf()))
    before = datetime.now(tz=UTC)

    set_llm_error_ignore(cache=cache, ignore_key=Key.SUMMARY_IGNORE, error=error)

    expires_at = cache.get_metadata(Key.SUMMARY_IGNORE).expires_at
    assert cache.get_text(Key.SUMMARY_IGNORE) == repr(error)
    if expected_hours is None:
        assert expires_at is None

    else:
        assert expires_at is not None
        assert timedelta(0) <= expires_at - before - timedelta(hours=expected_hours) < timedelta(seconds=5)
