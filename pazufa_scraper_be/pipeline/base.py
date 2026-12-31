import logging
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Protocol, Self

from pazufa_corelib.api_client.models import Vorgang

from pazufa_scraper_be.pardok import GesetzVorgang
from pazufa_scraper_be.pipeline.stats import Stats, StatsCounter, VorgangCounter

logger = logging.getLogger(__name__)


@dataclass
class Item:
    """A Vorgang on its way through the pipeline.

    Attributes:
        source: The Vorgang as delivered by PARDOK, completed by Protokolle that it does not link.
        vorgang: The Vorgang for the backend, set by the build step.
        problems: Temporary problems, e.g. a failed download. The Vorgang is still submitted, but processed again in the next run.
        is_accepted: Whether the backend accepted the Vorgang.
    """

    source: GesetzVorgang
    vorgang: Vorgang | None = None
    problems: list[str] = field(default_factory=list)
    is_accepted: bool = False


class DropItemError(Exception):
    """Raised by a step if the item can not be processed any further."""

    def __init__(self: Self, reason: str, counter: StatsCounter) -> None:
        """Init with the reason to log and the counter to increment."""
        super().__init__(reason)
        self.counter = counter


class Step(Protocol):
    """A step of the pipeline. Receives its dependencies when it is created and changes the item in place."""

    async def process(self: Self, item: Item) -> None:
        """Process the item.

        Raises:
            DropItemError: If the following steps should not be executed.
        """


class Pipeline:
    """Runs items through all steps, in order."""

    def __init__(self: Self, steps: Sequence[Step], stats: Stats) -> None:
        """Initialize the pipeline."""
        self._steps = steps
        self._stats = stats

    async def process(self: Self, source: GesetzVorgang) -> Item:
        """Run a Vorgang through all steps. A failure is logged and does not affect other Vorgänge."""
        item = Item(source=source)
        try:
            for step in self._steps:
                await step.process(item=item)

        except DropItemError as drop:
            self._stats.increment(drop.counter)
            msg = f"[{source.id}]: Dropped '{source.titel}'. {drop}"
            logger.warning(msg)

        except Exception:
            self._stats.increment(VorgangCounter.DROP_UNEXPECTED_ERROR)
            msg = f"[{source.id}]: Dropped '{source.titel}' because of an unexpected error."
            logger.exception(msg)

        if item.problems:
            self._stats.increment(VorgangCounter.INCOMPLETE)

        return item
