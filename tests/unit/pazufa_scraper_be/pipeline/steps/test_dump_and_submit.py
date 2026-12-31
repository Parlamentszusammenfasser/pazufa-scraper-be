import asyncio
import json
import logging
import uuid
from datetime import UTC, datetime, timedelta
from http import HTTPStatus
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from pazufa_corelib.api_client import AuthenticatedClient
from pazufa_corelib.api_client.models import Autor, Doktyp, Dokument, Gremium, Parlament, Station, Stationstyp, VgIdent, Vorgang, Vorgangstyp
from pazufa_corelib.api_client.types import UNSET

from pazufa_scraper_be.constants import SUBMISSION_ERROR_GRACE_PERIOD_DAYS
from pazufa_scraper_be.pipeline import Item, Stats
from pazufa_scraper_be.pipeline.stats import VorgangCounter
from pazufa_scraper_be.pipeline.steps import DumpVorgang, SubmitVorgang, submit
from pazufa_scraper_be.pipeline.steps.dump import get_dump_file_name, vorgang_to_json
from tests.unit.pazufa_scraper_be.helpers import make_vorgang, raw_entwurf

API_ID = uuid.UUID("6f0ac5c8-0d4e-5b8c-9a58-3a6a3d2f6a11")
VOLLTEXT = "Der Volltext"
LONG_AGO = datetime(2026, 1, 1, tzinfo=UTC)


def _vorgang(*, id_: str | None = "V-1", zp_start: datetime = LONG_AGO) -> Vorgang:
    dokument = Dokument(
        typ=Doktyp.ENTWURF,
        titel="Stärkung",
        volltext=VOLLTEXT,
        zp_modifiziert=zp_start,
        zp_referenz=zp_start,
        link="https://example.com/doc.pdf",
        hash_=[],
        autoren=[Autor(organisation="SPD")],
    )
    station = Station(
        zp_start=zp_start,
        gremium=Gremium(parlament=Parlament.BE, wahlperiode=20, name="Plenum"),
        typ=Stationstyp.PARL_INITIATIV,
        dokumente=[dokument],
    )
    return Vorgang(
        api_id=API_ID,
        titel="Stärkung",
        wahlperiode=20,
        typ=Vorgangstyp.GG_LAND_PARL,
        initiatoren=[Autor(organisation="SPD")],
        stationen=[station],
        ids=[VgIdent(id=id_, typ="vorgnr")] if id_ else UNSET,
        verfassungsaendernd=False,
    )


def _item(vorgang: Vorgang | None) -> Item:
    return Item(source=make_vorgang(raw_entwurf()), vorgang=vorgang)


class TestDump:
    """Tests for DumpVorgang."""

    @pytest.mark.parametrize(("include_volltext", "expected"), [(False, None), (True, VOLLTEXT)])
    def test_json_is_deterministic_and_optionally_contains_volltext(self, include_volltext: bool, expected: str | None) -> None:
        """Two dumps can be compared with a plain diff."""
        text = vorgang_to_json(vorgang=_vorgang(), include_volltext=include_volltext)

        payload = json.loads(text)
        assert payload["stationen"][0]["dokumente"][0].get("volltext") == expected
        assert text == json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n"

    @pytest.mark.parametrize(("id_", "expected"), [("V-1", "V-1.json"), ("V/1 2", "V_1_2.json"), (None, f"{API_ID}.json")])
    def test_file_name(self, id_: str | None, expected: str) -> None:
        """The name is safe and falls back to the api_id."""
        assert get_dump_file_name(vorgang=_vorgang(id_=id_)) == expected

    def test_writes_file_per_run(self, tmp_path: Path) -> None:
        """Every run has its own directory. Items without Vorgang are skipped."""
        step = DumpVorgang(debug_dir=tmp_path, started_at=datetime(2026, 11, 25, 9, 30, 15, tzinfo=UTC), include_volltext=False)

        asyncio.run(step.process(item=_item(None)))
        assert list(tmp_path.iterdir()) == []

        asyncio.run(step.process(item=_item(_vorgang())))
        assert (tmp_path / "20261125T093015" / "V-1.json").read_text(encoding="utf-8") == vorgang_to_json(vorgang=_vorgang(), include_volltext=False)


class TestSubmit:
    """Tests for SubmitVorgang."""

    def _submit(self, monkeypatch: pytest.MonkeyPatch, status: HTTPStatus, vorgang: Vorgang, stats: Stats, error_dir: Path | None = None) -> Item:
        async def _asyncio_detailed(**_: Any) -> SimpleNamespace:  # noqa: ANN401
            return SimpleNamespace(status_code=status, content=b"reason")

        monkeypatch.setattr(submit.vorgang_put, "asyncio_detailed", _asyncio_detailed)
        client = AuthenticatedClient(base_url="http://localhost", token="token")  # noqa: S106
        item = _item(vorgang)
        asyncio.run(SubmitVorgang(client=client, stats=stats, error_dir=error_dir).process(item=item))
        return item

    def test_accepted(self, monkeypatch: pytest.MonkeyPatch, stats: Stats, caplog: pytest.LogCaptureFixture) -> None:
        """Only 201 means that the backend accepted the Vorgang, which is logged."""
        with caplog.at_level(logging.INFO):
            assert self._submit(monkeypatch, HTTPStatus.CREATED, _vorgang(), stats).is_accepted

        assert "[V-1]: Submitted 'Stärkung' with 1 Stationen." in caplog.text
        assert stats.get(VorgangCounter.SUBMIT_ACCEPTED) == 1

    def test_rejected_is_saved(self, monkeypatch: pytest.MonkeyPatch, stats: Stats, tmp_path: Path) -> None:
        """The payload is saved for the backend devs if a directory is given."""
        item = self._submit(monkeypatch, HTTPStatus.UNPROCESSABLE_ENTITY, _vorgang(), stats, error_dir=tmp_path)

        assert not item.is_accepted
        assert json.loads((tmp_path / "422" / "V-1.json").read_text())["titel"] == "Stärkung"
        assert stats.get_by_status_code(counter=VorgangCounter.SUBMIT_REJECTED) == {"422": 1}
        assert stats.get_by_status_code(counter=VorgangCounter.SUBMIT_PENDING) == {}

    def test_recent_vorgang_has_grace_period(self, monkeypatch: pytest.MonkeyPatch, stats: Stats, tmp_path: Path) -> None:
        """PARDOK is often incomplete at first, so an error is expected."""
        zp_start = datetime.now(tz=UTC) - timedelta(days=SUBMISSION_ERROR_GRACE_PERIOD_DAYS - 1)

        item = self._submit(monkeypatch, HTTPStatus.CONFLICT, _vorgang(zp_start=zp_start), stats, error_dir=tmp_path)

        assert not item.is_accepted
        assert stats.get_by_status_code(counter=VorgangCounter.SUBMIT_PENDING) == {"409": 1}
        assert stats.get_by_status_code(counter=VorgangCounter.SUBMIT_REJECTED) == {}
        assert list(tmp_path.iterdir()) == []
