import asyncio
import json
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Self

from pazufa_corelib.api_client.models import Vorgang

from pazufa_scraper_be.pipeline.base import Item

logger = logging.getLogger(__name__)


def vorgang_to_json(*, vorgang: Vorgang, include_volltext: bool) -> str:
    """Serialize the payload that would be submitted to the API as deterministic JSON.

    Keys are sorted, so two dumps of the same data can be compared with a plain diff.

    Args:
        vorgang: Vorgang as it would be submitted.
        include_volltext: Whether to keep the (large) ``volltext`` of the Dokumente. The text hash stays part of every Dokument either way.

    Returns:
        JSON string with a trailing newline.
    """
    payload = vorgang.to_dict()

    if not include_volltext:
        for station in payload.get("stationen", []):
            for dokument in station.get("dokumente", []):
                if isinstance(dokument, dict):
                    dokument.pop("volltext", None)

    return json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def get_dump_file_name(*, vorgang: Vorgang) -> str:
    """Return a file system safe file name for the Vorgang, based on its PARDOK id."""
    id_ = vorgang.ids[0].id if vorgang.ids else str(vorgang.api_id)
    return re.sub(r"[^\w.-]", "_", id_) + ".json"


def write_text(*, path: Path, text: str) -> None:
    """Write a file and create missing directories. Blocks, so run it in a thread."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class DumpVorgang:
    """Saves the payload as JSON file, e.g. to inspect or compare runs.

    Files are saved to ``<debug dir>/<start of the run>/<Vorgang id>.json``.
    """

    def __init__(self: Self, debug_dir: Path, started_at: datetime, *, include_volltext: bool) -> None:
        """Initialize the step."""
        self._run_dir = debug_dir / started_at.strftime("%Y%m%dT%H%M%S")
        self._include_volltext = include_volltext

    async def process(self: Self, item: Item) -> None:
        """Write the built Vorgang to a file."""
        if item.vorgang is None:
            return

        dump_file = self._run_dir / get_dump_file_name(vorgang=item.vorgang)
        content = vorgang_to_json(vorgang=item.vorgang, include_volltext=self._include_volltext)
        await asyncio.to_thread(write_text, path=dump_file, text=content)
        logger.debug("[%s]: Saved to %s", item.source.id, dump_file)
