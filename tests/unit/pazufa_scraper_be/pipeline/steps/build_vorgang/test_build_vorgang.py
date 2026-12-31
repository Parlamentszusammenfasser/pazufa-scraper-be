"""Tests for the entire build step, including rules and Stationen."""

import asyncio
import logging
import uuid
from datetime import UTC, datetime
from typing import Any

import pytest
from pazufa_corelib.api_client.models import Dokument, Stationstyp, Vorgang, Vorgangstyp
from pazufa_corelib.api_client.types import UNSET

from pazufa_scraper_be.cache import DokumentCaches, Key
from pazufa_scraper_be.constants import SCRAPER_UUID
from pazufa_scraper_be.corrections import ReplaceValue, apply_corrections
from pazufa_scraper_be.pardok import Beratungsstand, GesetzVorgang
from pazufa_scraper_be.pipeline import DropItemError, Item, Stats
from pazufa_scraper_be.pipeline.stats import DokumentCounter, VorgangCounter
from pazufa_scraper_be.pipeline.steps import BuildVorgang
from tests.unit.pazufa_scraper_be.helpers import (
    TITEL,
    fill_caches,
    make_vorgang,
    raw_ausschussberatung,
    raw_drucksache,
    raw_entwurf,
    raw_gvbl,
    raw_lesung,
    raw_position,
)

INNEN = "Ausschuss für Inneres"
HAUPT = "Hauptausschuss"


@pytest.fixture
def build(caches: DokumentCaches, stats: Stats) -> Any:  # noqa: ANN401
    """Return a function that builds a Vorgang whose PDFs are all cached."""

    def _build(vorgang: GesetzVorgang) -> Vorgang:
        fill_caches(caches=caches, vorgang=vorgang)
        item = Item(source=vorgang)
        asyncio.run(BuildVorgang(caches=caches, stats=stats).process(item=item))
        assert item.vorgang is not None
        return item.vorgang

    return _build


def _summary(vorgang: Vorgang) -> list[tuple[Stationstyp, str, list[str]]]:
    """Return typ, Gremium and file names of all Stationen."""
    return [
        (
            station.typ,
            station.gremium.name,
            [dokument.link.rpartition("/")[-1].removesuffix(".pdf") for dokument in station.dokumente if isinstance(dokument, Dokument)],
        )
        for station in vorgang.stationen
    ]


def test__entire_vorgang(build: Any) -> None:  # noqa: ANN401
    """A Vorgang with all usual steps."""
    result = build(
        make_vorgang(
            raw_entwurf(),
            raw_lesung("I. Lesung", "2", "12.11.2026"),
            raw_ausschussberatung(INNEN, "iso", "3", "16.11.2026"),
            raw_drucksache("Beschlussempfehlung", "0030", "17.11.2026", urheber=[HAUPT])
            | {"erlaeuterung": [{"main": "Beschlussempfehlung des Ausschusses für Inneres vom 16. November 2026"}]},
            raw_lesung("II. Lesung", "3", "26.11.2026", id_="D-3"),
            raw_gvbl("31", "01.12.2026", "05.12.2026"),
            beratungsstaende={"D-3": Beratungsstand.Angenommen},
        )
    )

    assert _summary(result) == [
        (Stationstyp.PARL_INITIATIV, "Plenum", ["d20-0016"]),
        (Stationstyp.PARL_VOLLVLSGN, "Plenum", ["p20-2-wp"]),
        (Stationstyp.PARL_AUSSCHBER, INNEN, ["iso20-3-bp", "iso20-3-ip", "d20-0030"]),
        (Stationstyp.PARL_VOLLVLSGN, "Plenum", ["p20-3-wp"]),
        (Stationstyp.PARL_AKZEPTANZ, "Plenum", []),
        (Stationstyp.POSTPARL_GSBLT, "Gesetzesblatt", ["g2631"]),
    ]
    assert [station.meta_tiebreaker for station in result.stationen] == [0, 1, 2, 3, 4, 5]
    assert result.stationen[-1].zp_start == datetime(2026, 12, 5, tzinfo=UTC)
    assert result.api_id == uuid.uuid5(SCRAPER_UUID, "V-1")
    assert (result.titel, result.typ) == (TITEL, Vorgangstyp.GG_LAND_PARL)
    assert [(ident.typ, ident.id) for ident in result.ids or []] == [("vorgnr", "V-1"), ("initdrucks", "20/0016")]
    assert len(result.initiatoren) == 2


def test__kurztitel_and_haushalt(build: Any, caches: DokumentCaches) -> None:  # noqa: ANN401
    """The Kurztitel is the one of the Gesetzentwurf. A Haushaltsgesetz has its own typ."""
    vorgang = make_vorgang(raw_entwurf(), titel="Haushaltsgesetz 2028/2029")
    position = vorgang.positionen[0]
    caches.get(art=position.art, pdf=position.pdfs[0])[Key.SHORT_TITEL] = "Haushalt"

    result = build(vorgang)

    assert (result.kurztitel, result.typ) == ("Haushalt", Vorgangstyp.GG_LAND_PARL_HAUSHALT)


@pytest.mark.parametrize("beratungsstand", [None, Beratungsstand.Vertagt])
def test__debate_without_outcome_is_dropped(build: Any, beratungsstand: Beratungsstand | None) -> None:  # noqa: ANN401
    """It is no Lesung. Ausschussberatungen before and after it belong together."""
    vorgang = make_vorgang(
        raw_entwurf(),
        raw_lesung("I. Lesung", "2", "12.11.2026"),
        raw_ausschussberatung(INNEN, "iso", "3", "16.11.2026"),
        raw_lesung("Behandlung im Plenum", "3", "26.11.2026", id_="D-3"),
        raw_ausschussberatung(INNEN, "iso", "4", "30.11.2026"),
        beratungsstaende={"D-3": beratungsstand} if beratungsstand else {},
    )

    assert _summary(build(vorgang))[1:] == [
        (Stationstyp.PARL_VOLLVLSGN, "Plenum", ["p20-2-wp"]),
        (Stationstyp.PARL_AUSSCHBER, INNEN, ["iso20-3-bp", "iso20-3-ip", "iso20-4-bp", "iso20-4-ip"]),
    ]


@pytest.mark.parametrize(
    ("beratungsstand", "expected"),
    [
        (Beratungsstand.Zurueckgezogen, [Stationstyp.PARL_ZURUECKGZ]),
        (Beratungsstand.Abgelehnt, [Stationstyp.PARL_VOLLVLSGN, Stationstyp.PARL_ABLEHNUNG]),
        (Beratungsstand.Angenommen, [Stationstyp.PARL_VOLLVLSGN, Stationstyp.PARL_AKZEPTANZ]),
    ],
)
def test__debate_with_outcome_after_lesung_i(build: Any, beratungsstand: Beratungsstand, expected: list[Stationstyp]) -> None:  # noqa: ANN401
    """The backend requires a debate right before a vote, but not before a withdrawal."""
    result = build(
        make_vorgang(
            raw_entwurf(),
            raw_lesung("I. Lesung", "2", "12.11.2026"),
            raw_lesung("Behandlung im Plenum", "3", "26.11.2026", id_="D-3"),
            beratungsstaende={"D-3": beratungsstand},
        )
    )

    assert [typ for typ, _, _ in _summary(result)][2:] == expected
    assert [station.titel for station in result.stationen if station.typ == Stationstyp.PARL_VOLLVLSGN][1:] == ["II. Lesung"] * (len(expected) - 1)
    assert [station.meta_tiebreaker for station in result.stationen] == list(range(len(result.stationen)))


def test__vote_after_lesung_ii_is_lesung_iii(build: Any) -> None:  # noqa: ANN401
    """Only the last one decides."""
    result = build(
        make_vorgang(
            raw_entwurf(),
            raw_lesung("II. Lesung", "3", "26.11.2026", id_="D-3"),
            raw_lesung("Behandlung im Plenum", "4", "10.12.2026", id_="D-4"),
            beratungsstaende={"D-3": Beratungsstand.Angenommen, "D-4": Beratungsstand.Abgelehnt},
        )
    )

    assert [station.titel for station in result.stationen][1:] == ["II. Lesung", "III. Lesung", "Abgelehnt"]


def test__aenderungsantrag_belongs_to_next_lesung(build: Any) -> None:  # noqa: ANN401
    """Even if it was entered after the Lesung of the same day."""
    vorgang = make_vorgang(
        raw_entwurf(),
        raw_lesung("I. Lesung", "2", "12.11.2026"),
        raw_lesung("II. Lesung", "3", "26.11.2026"),
        raw_drucksache("Änderungsantrag", "0016-1", "26.11.2026"),
    )

    assert _summary(build(vorgang))[-1] == (Stationstyp.PARL_VOLLVLSGN, "Plenum", ["p20-3-wp", "d20-0016-1"])


def test__position_belongs_to_the_one_given_by_a_correction(build: Any, stats: Stats) -> None:  # noqa: ANN401
    """The document keeps its own data, and it does not matter that there is another Lesung."""
    vorgang = make_vorgang(
        raw_entwurf(),
        raw_drucksache("Antrag", "0016-1", "10.11.2026", id_="D-2"),
        raw_lesung("I. Lesung", "2", "12.11.2026", id_="D-3"),
        raw_lesung("II. Lesung", "3", "26.11.2026", id_="D-4"),
    )
    correction = ReplaceValue(vorgang_id="V-1", position_id="D-2", reason="Test", field="belongs_to", wrong=None, right="D-3")

    result = build(apply_corrections(vorgaenge=[vorgang], corrections=[correction]).vorgaenge[0])

    assert _summary(result)[1:] == [
        (Stationstyp.PARL_VOLLVLSGN, "Plenum", ["p20-2-wp", "d20-0016-1"]),
        (Stationstyp.PARL_VOLLVLSGN, "Plenum", ["p20-3-wp"]),
    ]
    assert result.stationen[1].zp_start == datetime(2026, 11, 12, tzinfo=UTC)
    assert result.stationen[1].dokumente[1].drucksnr == "20/0016-1"
    assert stats.get(DokumentCounter.LEFT_OUT) == 0


def test__aenderungsantrag_waits_for_lesung(build: Any, stats: Stats) -> None:  # noqa: ANN401
    """The backend would never remove a Station of its own, so we do not submit one."""
    vorgang = make_vorgang(raw_entwurf(), raw_drucksache("Änderungsantrag", "0016-1", "26.11.2026"))

    assert len(_summary(build(vorgang))) == 1
    assert stats.get(DokumentCounter.HELD_BACK) == 1


def test__split_lesung_is_a_single_station(build: Any) -> None:  # noqa: ANN401
    """The outcome of every part counts, and a PDF used by several parts is submitted once."""
    vorgang = make_vorgang(
        raw_entwurf(),
        raw_lesung("II. Lesung", "3", "26.11.2026"),
        raw_lesung("II. Lesung", "3", "26.11.2026"),
        raw_lesung("II. Lesung", "4", "27.11.2026", id_="D-4"),
        beratungsstaende={"D-4": Beratungsstand.Abgelehnt},
    )

    assert _summary(build(vorgang))[1:] == [
        (Stationstyp.PARL_VOLLVLSGN, "Plenum", ["p20-3-wp", "p20-4-wp"]),
        (Stationstyp.PARL_ABLEHNUNG, "Plenum", []),
    ]


def test__joint_lesung_becomes_two_stationen(build: Any) -> None:  # noqa: ANN401
    """Only the II. Lesung has documents, otherwise the backend could not distinguish them."""
    vorgang = make_vorgang(
        raw_entwurf(),
        raw_drucksache("Änderungsantrag", "0016-1", "25.11.2026"),
        raw_lesung("I. und II. Lesung", "3", "26.11.2026", id_="D-3"),
        beratungsstaende={"D-3": Beratungsstand.Angenommen},
    )

    result = build(vorgang)

    assert _summary(result) == [
        (Stationstyp.PARL_INITIATIV, "Plenum", ["d20-0016"]),
        (Stationstyp.PARL_VOLLVLSGN, "Plenum", []),
        (Stationstyp.PARL_VOLLVLSGN, "Plenum", ["p20-3-wp", "d20-0016-1"]),
        (Stationstyp.PARL_AKZEPTANZ, "Plenum", []),
    ]
    assert [station.titel for station in result.stationen[1:3]] == ["I. Lesung", "II. Lesung"]


def test__lesung_after_referral_is_a_station_of_its_own(build: Any) -> None:  # noqa: ANN401
    """The Plenum can refer a Vorgang back to an Ausschuss in the II. Lesung. The Änderungsantrag must not hide that."""
    result = build(
        make_vorgang(
            raw_entwurf(),
            raw_drucksache("Änderungsantrag", "0016-1", "20.11.2026"),
            raw_lesung("II. Lesung", "3", "26.11.2026"),
            raw_ausschussberatung(HAUPT, "h", "4", "02.12.2026"),
            raw_lesung("II. Lesung", "5", "10.12.2026", id_="D-5"),
            beratungsstaende={"D-5": Beratungsstand.Angenommen},
        )
    )

    assert [typ for typ, _, _ in _summary(result)] == [
        Stationstyp.PARL_INITIATIV,
        Stationstyp.PARL_VOLLVLSGN,
        Stationstyp.PARL_AUSSCHBER,
        Stationstyp.PARL_VOLLVLSGN,
        Stationstyp.PARL_AKZEPTANZ,
    ]


def test__only_the_last_lesung_decides(build: Any) -> None:  # noqa: ANN401
    """A Gesetz accepted in the II. Lesung is not final if there is a III. one."""
    result = build(
        make_vorgang(
            raw_entwurf(),
            raw_lesung("II. Lesung", "3", "26.11.2026", id_="D-3"),
            raw_lesung("III. Lesung", "4", "10.12.2026", id_="D-4"),
            beratungsstaende={"D-3": Beratungsstand.Angenommen, "D-4": Beratungsstand.Abgelehnt},
        )
    )

    assert [typ for typ, _, _ in _summary(result)] == [
        Stationstyp.PARL_INITIATIV,
        Stationstyp.PARL_VOLLVLSGN,
        Stationstyp.PARL_VOLLVLSGN,
        Stationstyp.PARL_ABLEHNUNG,
    ]


def test__ausschussberatungen_are_merged_unless_plenum_met_in_between(build: Any) -> None:  # noqa: ANN401
    """Only consecutive debates of the same Ausschuss form a Station."""
    vorgang = make_vorgang(
        raw_entwurf(),
        raw_ausschussberatung(INNEN, "iso", "3", "10.11.2026"),
        raw_ausschussberatung(HAUPT, "h", "3", "11.11.2026"),
        raw_ausschussberatung(INNEN, "iso", "4", "12.11.2026"),
        raw_lesung("I. Lesung", "3", "20.11.2026"),
        raw_ausschussberatung(INNEN, "iso", "5", "25.11.2026"),
    )

    assert _summary(build(vorgang))[1:] == [
        (Stationstyp.PARL_AUSSCHBER, INNEN, ["iso20-3-bp", "iso20-3-ip", "iso20-4-bp", "iso20-4-ip"]),
        (Stationstyp.PARL_AUSSCHBER, HAUPT, ["h20-3-bp", "h20-3-ip"]),
        (Stationstyp.PARL_VOLLVLSGN, "Plenum", ["p20-3-wp"]),
        (Stationstyp.PARL_AUSSCHBER, INNEN, ["iso20-5-bp", "iso20-5-ip"]),
    ]


def test__beschlussempfehlung_without_protokoll(build: Any) -> None:  # noqa: ANN401
    """It gets the typ and Gremium of the Ausschussberatung, so the backend can add the Protokoll later."""
    pending = raw_position(art="A", typ="Ausschussberatung", nummer="2", datum="02.12.2026", urheber=[HAUPT])
    vorgang = make_vorgang(raw_entwurf(), pending, raw_drucksache("Beschlussempfehlung", "0039", "02.12.2026", urheber=[HAUPT]))

    assert _summary(build(vorgang))[1:] == [(Stationstyp.PARL_AUSSCHBER, HAUPT, ["d20-0039"])]


def test__ergaenzung_and_gvbl_are_merged(build: Any) -> None:  # noqa: ANN401
    """An Ergänzung belongs to the Gesetzentwurf, and all publications form one Station."""
    vorgang = make_vorgang(
        raw_entwurf(typ="Vorlage zur Beschlussfassung (Gesetzentwurf)"),
        raw_entwurf(typ="Vorlage zur Beschlussfassung (Gesetzentwurf/Ergänzung)", nummer="0017", datum="02.11.2026"),
        raw_gvbl("31", "01.12.2026", "05.12.2026"),
        raw_gvbl("32", "02.12.2026", "06.12.2026"),
    )

    assert _summary(build(vorgang)) == [
        (Stationstyp.PARL_INITIATIV, "Plenum", ["d20-0016", "d20-0017"]),
        (Stationstyp.POSTPARL_GSBLT, "Gesetzesblatt", ["g2631", "g2632"]),
    ]


def test__drucksache_without_stationstyp_is_left_out(build: Any, stats: Stats) -> None:  # noqa: ANN401
    """The backend would reject the entire Vorgang, so somebody has to have a look instead."""
    vorgang = make_vorgang(raw_entwurf(), raw_drucksache("Mitteilung zur Kenntnisnahme", "0050", "02.12.2026"))

    assert _summary(build(vorgang)) == [(Stationstyp.PARL_INITIATIV, "Plenum", ["d20-0016"])]
    assert stats.notices == ["[V-1]: Left out Mitteilung zur Kenntnisnahme 20/0050, no Stationstyp fits."]
    assert stats.get(DokumentCounter.LEFT_OUT) == 1


def test__publication_replaces_missing_beratungsstand(build: Any, stats: Stats) -> None:  # noqa: ANN401
    """Only accepted Gesetze are published."""
    vorgang = make_vorgang(
        raw_entwurf(),
        raw_lesung("I. Lesung", "2", "12.11.2026"),
        raw_lesung("II. Lesung", "3", "26.11.2026"),
        raw_gvbl("31", "01.12.2026", "05.12.2026"),
    )

    assert [typ for typ, _, _ in _summary(build(vorgang))][-3:] == [Stationstyp.PARL_VOLLVLSGN, Stationstyp.PARL_AKZEPTANZ, Stationstyp.POSTPARL_GSBLT]
    assert "Counts as 'Angenommen'" in stats.notices[0]


@pytest.mark.parametrize(
    ("typ", "beratungsstand", "is_reported"),
    [("I. Lesung", None, False), ("II. Lesung", None, True), ("II. Lesung", Beratungsstand.Vertagt, True), ("II. Lesung", Beratungsstand.Abgelehnt, False)],
)
def test__missing_beratungsstand_is_reported(
    build: Any,  # noqa: ANN401
    stats: Stats,
    typ: str,
    beratungsstand: Beratungsstand | None,
    is_reported: bool,
) -> None:
    """PARDOK could use a new value, which the API does not tell us. After the first Lesung, there is no outcome yet."""
    beratungsstaende = {"D-2": beratungsstand} if beratungsstand else {}
    vorgang = make_vorgang(raw_entwurf(), raw_lesung(typ, "3", "26.11.2026", id_="D-2"), beratungsstaende=beratungsstaende)

    build(vorgang)

    assert bool(stats.notices) is is_reported


def test__volksbegehren(build: Any) -> None:  # noqa: ANN401
    """It starts with an Unterrichtung instead of a Gesetzentwurf."""
    vorgang = make_vorgang(raw_drucksache("Unterrichtung", "0016", "01.11.2026"), raw_lesung("I. Lesung", "2", "12.11.2026"))

    result = build(vorgang)

    assert _summary(result)[0] == (Stationstyp.PARL_INITIATIV, "Plenum", ["d20-0016"])
    assert result.stationen[0].dokumente[0].titel == TITEL


def test__zp_modifiziert_before_zp_start_is_left_out(build: Any, caches: DokumentCaches) -> None:  # noqa: ANN401
    """The backend rejects such a Station."""
    vorgang = make_vorgang(raw_entwurf())
    position = vorgang.positionen[0]
    caches.get(art=position.art, pdf=position.pdfs[0])[Key.LAST_MODIFIED] = datetime(2026, 10, 30, tzinfo=UTC)

    assert build(vorgang).stationen[0].zp_modifiziert is UNSET


@pytest.mark.parametrize(
    ("vorgang", "counter"),
    [
        (make_vorgang(raw_entwurf()), VorgangCounter.DROP_NO_STATIONS),
        (make_vorgang(raw_lesung("I. Lesung", "2", "12.11.2026")), VorgangCounter.DROP_INCORRECT),
    ],
)
def test__unusable_vorgang_is_dropped(caches: DokumentCaches, stats: Stats, vorgang: GesetzVorgang, counter: VorgangCounter) -> None:
    """Without cached documents or without Gesetzentwurf there is nothing to submit."""
    with pytest.raises(DropItemError) as error:
        asyncio.run(BuildVorgang(caches=caches, stats=stats).process(item=Item(source=vorgang)))

    assert error.value.counter == counter


def test__debug_logs_name_the_applied_rules(build: Any, caplog: pytest.LogCaptureFixture) -> None:  # noqa: ANN401
    """One line per decision that changes the result, and one per Station."""
    with caplog.at_level(logging.DEBUG):
        build(
            make_vorgang(
                raw_entwurf(id_="D-1"),
                raw_ausschussberatung(INNEN, "inn", "3", "20.11.2026", id_="D-2"),
                raw_ausschussberatung(INNEN, "inn", "4", "27.11.2026", id_="D-3"),
            )
        )

    messages = [record.getMessage() for record in caplog.records if "build_vorgang" in record.name]
    assert messages[0].startswith("[V-1 - D-3]: Merged 'Ausschussberatung' into D-2 (Ausschussberatung, INN 20/3). Rule: Merge Ausschussberatungen")
    assert messages[1:] == [
        "[V-1 - D-1]: Station 1 is parl-initiativ (Plenum) from 'Antrag (Gesetzentwurf)' with 1 documents.",
        f"[V-1 - D-2]: Station 2 is parl-ausschber ({INNEN}) from 'Ausschussberatung' with 4 documents.",
        "[V-1]: Built as gg-land-parl with 2 Stationen.",
    ]
