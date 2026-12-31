import logging
from collections.abc import Iterator
from pathlib import Path

import pytest

from pazufa_scraper_be.cache import DokumentCaches
from pazufa_scraper_be.pipeline import Stats


@pytest.fixture(autouse=True)
def _reset_log_level() -> Iterator[None]:
    """Undo what ``__main__.main`` configures."""
    yield
    logging.getLogger("pazufa_scraper_be").setLevel(logging.NOTSET)


@pytest.fixture
def caches(tmp_path: Path) -> DokumentCaches:
    """Return caches in a temporary directory."""
    return DokumentCaches(cache_dir=tmp_path / "cache")


@pytest.fixture
def stats() -> Stats:
    """Return empty stats."""
    return Stats()
