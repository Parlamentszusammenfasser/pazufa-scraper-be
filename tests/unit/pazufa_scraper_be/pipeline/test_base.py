import asyncio

import pytest

from pazufa_scraper_be.pipeline import DropItemError, Item, Pipeline, Stats
from pazufa_scraper_be.pipeline.stats import LLMCounter, VorgangCounter
from tests.unit.pazufa_scraper_be.helpers import make_vorgang, raw_entwurf


class _Step:
    def __init__(self, *, error: Exception | None = None, problem: str | None = None) -> None:
        self.calls = 0
        self._error = error
        self._problem = problem

    async def process(self, item: Item) -> None:
        self.calls += 1
        if self._problem:
            item.problems.append(self._problem)

        if self._error:
            raise self._error


@pytest.mark.parametrize(
    ("error", "counter"),
    [
        (DropItemError(reason="nothing to do", counter=VorgangCounter.DROP_NO_STATIONS), VorgangCounter.DROP_NO_STATIONS),
        (RuntimeError("bug"), VorgangCounter.DROP_UNEXPECTED_ERROR),
    ],
)
def test__pipeline__stops_at_failing_step(stats: Stats, error: Exception, counter: VorgangCounter) -> None:
    """The following steps are not executed, but the error does not leave the pipeline."""
    steps = [_Step(), _Step(error=error), _Step()]

    item = asyncio.run(Pipeline(steps=steps, stats=stats).process(source=make_vorgang(raw_entwurf())))

    assert [step.calls for step in steps] == [1, 1, 0]
    assert stats.get(counter) == 1
    assert not item.is_accepted


def test__pipeline__continues_despite_of_temporary_problems(stats: Stats) -> None:
    """An incomplete Vorgang is still useful."""
    steps = [_Step(problem="no connection"), _Step()]

    asyncio.run(Pipeline(steps=steps, stats=stats).process(source=make_vorgang(raw_entwurf())))

    assert steps[1].calls == 1
    assert stats.get(VorgangCounter.INCOMPLETE) == 1


def test__stats__counts(stats: Stats) -> None:
    """Counters start at zero and are identified by their name."""
    stats.increment(LLMCounter.summarize_art("drucksache"))
    stats.increment(VorgangCounter.TOTAL, by=3)
    stats.increment(VorgangCounter.TOTAL)

    assert stats.get(VorgangCounter.UNCHANGED) == 0
    assert stats.as_dict() == {"LLM/summarize/drucksache": 1, "Vorgang/total": 4}
