import asyncio

import httpx

from pazufa_scraper_be.pardok import Beratungsstand, LoadedGesetze, create_pardok_client, load_gesetze
from tests.unit.pazufa_scraper_be.helpers import FakeServer, raw_drucksache, raw_entwurf, raw_lesung, raw_vorgang


def _load(raw_vorgaenge: list[dict], outcomes: dict[str, list[dict]]) -> LoadedGesetze:
    def _handler(request: httpx.Request) -> httpx.Response:
        documents = raw_vorgaenge if request.url.path.endswith("/vorgang") else outcomes.get(request.url.params["f.beratungsstand"], [])
        return httpx.Response(200, json={"numFound": len(documents), "documents": documents})

    client = create_pardok_client(api_key="key", transport=FakeServer(handler=_handler).transport())
    return asyncio.run(load_gesetze(client=client, wahlperiode=20))


def test__load_gesetze__adds_beratungsstand() -> None:
    """The outcome of a Lesung is queried separately and assigned by id."""
    raw = raw_vorgang(raw_entwurf(), raw_lesung("I. Lesung", "2", "12.11.2026", id_="D-1"), raw_lesung("II. Lesung", "3", "26.11.2026", id_="D-2"))

    loaded = _load(raw_vorgaenge=[raw], outcomes={"Angenommen": [{"id": [{"main": "D-2"}]}]})

    assert [position.beratungsstand for position in loaded.vorgaenge[0].positionen] == [frozenset(), frozenset(), {Beratungsstand.Angenommen}]
    assert loaded.invalid_ids == []


def test__load_gesetze__reports_broken_vorgang() -> None:
    """A Vorgang we can not parse does not affect the others."""
    broken = raw_vorgang(raw_entwurf(), id_="V-2")
    del broken["vorgangsdeskriptor"]

    loaded = _load(raw_vorgaenge=[broken, raw_vorgang(raw_entwurf())], outcomes={})

    assert [vorgang.id for vorgang in loaded.vorgaenge] == ["V-1"]
    assert loaded.invalid_ids == ["V-2"]


def test__load_gesetze__selects_gesetze_by_content() -> None:
    """Neither the Vorgangstyp nor the exact typ of the documents has to be known."""
    renamed = raw_vorgang(raw_entwurf(typ="Gesetzentwurf (neu)"), id_="V-1") | {"vorgangstyp": [{"main": "Gesetzgebung"}]}
    volksbegehren = raw_vorgang(raw_drucksache("Unterrichtung", "0002", "01.11.2026"), raw_lesung("I. Lesung", "2", "12.11.2026"), id_="V-2")
    anfrage = raw_vorgang(raw_drucksache("Schriftliche Anfrage", "0003", "01.11.2026"), id_="V-3")

    loaded = _load(raw_vorgaenge=[renamed, volksbegehren, anfrage], outcomes={})

    assert [vorgang.id for vorgang in loaded.vorgaenge] == ["V-1", "V-2"]
    assert loaded.notices == [
        "PARDOK uses an unknown Vorgangstyp: 'Gesetzgebung', e.g. in V-1.",
        "PARDOK uses an unknown Dokumenttyp: 'Gesetzentwurf (neu)', e.g. in V-1.",
    ]


def test__load_gesetze__reports_every_unknown_value_once() -> None:
    """Also those of other Vorgänge, they could be renamed Gesetze."""
    raw_vorgaenge = [raw_vorgang(raw_drucksache("Neu", "0001", "01.11.2026"), id_=f"V-{n}") for n in (1, 2)]

    assert _load(raw_vorgaenge=raw_vorgaenge, outcomes={}).notices == ["PARDOK uses an unknown Dokumenttyp: 'Neu', e.g. in V-1."]
