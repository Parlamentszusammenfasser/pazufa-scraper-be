from datetime import UTC, datetime
from pathlib import Path
from typing import Self

from pazufa_corelib.cache import Cache as _Cache
from pazufa_corelib.cache import FileSystemBackend, Value
from pazufa_corelib.cache import Key as _Key

from pazufa_scraper_be.pardok.models import DokArt, Pdf

_DOKUMENT_SUB_DIR = "dokument"
_HISTORY_SUB_DIR = ".history"


class Key(_Key):
    """Keys for Cache."""

    URL = "URL"
    TEXT = "TEXT"
    SUMMARY = "SUMMARY"
    DOCUMENT = "DOCUMENT"
    SHORT_TITEL = "SHORT_TITEL"
    LAST_CHECKED = "LAST_CHECKED"
    DOWNLOAD_TIME = "DOWNLOAD_TIME"
    LAST_MODIFIED = "LAST_MODIFIED"
    SUMMARY_IGNORE = "SUMMARY_IGNORE"
    SHORT_TITEL_IGNORE = "SHORT_TITEL_IGNORE"


class Cache(_Cache[FileSystemBackend]):
    """Container for document cache."""

    def __init__(self: Self, base_dir: Path, name: str) -> None:
        """Init Document Cache using FileSystemBackend."""
        self.name = name
        super().__init__(backend=FileSystemBackend(base_dir=Path(base_dir) / name))

    def update_last_checked(self: Self) -> None:
        """Signal that remote got just checked."""
        return self.set_timestamp(key=Key.LAST_CHECKED, value=datetime.now(UTC))

    def get_last_checked(self: Self) -> datetime | None:
        """Get datetime when last modified happened or None if non."""
        if self.has_entry(key=Key.LAST_CHECKED):
            return self.get_timestamp(key=Key.LAST_CHECKED)

        return None

    def _get_model_specific_summary_file_path(self: Self, llm_model_name: str) -> Path:
        summary_file = self.backend.get_file_path(key=Key.SUMMARY, value_type=Value.TEXT)
        return self.backend.directory / str(summary_file.stem + "_" + llm_model_name.replace("/", "__") + summary_file.suffix)

    def exist_model_specific_summary(self: Self, llm_model_name: str) -> bool:
        """Check if model specific summary exists."""
        return self._get_model_specific_summary_file_path(llm_model_name=llm_model_name).exists()

    def set_model_specific_summary(self: Self, llm_model_name: str, summary: str) -> None:
        """Write to model specific summary."""
        self._get_model_specific_summary_file_path(llm_model_name=llm_model_name).write_text(summary)

    def link_model_specific_summary_file(self: Self, llm_model_name: str) -> None:
        """Create a symlink from summary_file pointing to the model-specific summary file."""
        key = Key.SUMMARY

        summary_file = self.backend.get_file_path(key=key, value_type=Value.TEXT)
        model_specific_summary_file = self._get_model_specific_summary_file_path(llm_model_name=llm_model_name)

        summary_file.unlink(missing_ok=True)
        summary_file.symlink_to(model_specific_summary_file.relative_to(summary_file.parent))
        self.backend.set_metadata(key=key, value_type=Value.TEXT, ttl=None)

    def keys(self: Self) -> set[str]:
        """Return the keys of all entries, including expired ones."""
        return {file.stem.removeprefix(".") for file in self.backend.directory.glob(".*.metadata")}

    def reset(self: Self) -> None:
        """Reset Cache by moving all entries to subdirectory."""
        history_dir = self.backend.directory / _HISTORY_SUB_DIR
        history_dir.mkdir(parents=True, exist_ok=True)

        existing = [int(p.name) for p in history_dir.iterdir() if p.is_dir() and p.name.isdigit()]
        n = max(existing, default=0) + 1
        version_dir = history_dir / str(n)
        version_dir.mkdir()

        for file in self.backend.directory.iterdir():
            if file.is_file():
                file.rename(version_dir / file.name)


class DokumentCaches:
    """Gives access to the caches of all PDFs. A PDF used by several Positionen or Vorgänge has one cache."""

    def __init__(self: Self, cache_dir: Path) -> None:
        """Initialize with the directory containing the caches of all Wahlperioden."""
        self._cache_dir = cache_dir

    def get(self: Self, art: DokArt, pdf: Pdf) -> Cache:
        """Return the cache of a PDF.

        The location is derived from the URL, e.g. ``.../VT/19/AusschussPr/h/h19-105-bp.pdf`` is cached in ``19/dokument/APr/h/h19-105-bp``.

        Raises:
            ValueError: If the URL does not look as expected.
        """
        parts = pdf.path.parts
        if ".." in parts or "VT" not in parts or len(relevant_parts := parts[parts.index("VT") + 1 :]) < 3:  # noqa: PLR2004
            msg = f"Can not derive cache location from URL: {pdf.url}"
            raise ValueError(msg)

        wahlperiode, _, *name = relevant_parts
        return Cache(base_dir=self._cache_dir / wahlperiode / _DOKUMENT_SUB_DIR, name=str(Path(art, *name)))
