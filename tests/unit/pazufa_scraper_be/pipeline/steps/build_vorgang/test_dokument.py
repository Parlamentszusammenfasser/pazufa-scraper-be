from datetime import UTC, datetime
from typing import Any

import pytest
from pazufa_corelib.api_client.models import Doktyp
from pazufa_corelib.api_client.types import UNSET

from pazufa_scraper_be.cache import DokumentCaches, Key
from pazufa_scraper_be.pipeline.steps.build_vorgang.dokument import build_dokument, get_ausschuss, get_autoren, get_doktyp, get_titel, is_federfuehrend
from tests.unit.pazufa_scraper_be.helpers import (
    TITEL,
    fill_caches,
    make_position,
    make_vorgang,
    raw_ausschussberatung,
    raw_drucksache,
    raw_entwurf,
    raw_gvbl,
    raw_lesung,
)

DATUM = "01.11.2026"
AUSSCHUSSBERATUNG = raw_ausschussberatung("Hauptausschuss (federführend)", "h", "9", DATUM)


@pytest.mark.parametrize(
    ("raw", "doktyp", "titel"),
    [
        (raw_entwurf(), Doktyp.ENTWURF, TITEL),
        (raw_drucksache("Beschlussempfehlung", "0020", DATUM), Doktyp.BESCHLUSSEMPF, "Ausschuss Beschlussempfehlung - 20/0020"),
        (raw_drucksache("Änderungsantrag", "0016-1", DATUM), Doktyp.ANTRAG, "Änderungsantrag - 20/0016-1"),
        (raw_drucksache("Mitteilung zur Kenntnisnahme", "0022", DATUM), Doktyp.SONSTIG, "Drucksache - 20/0022"),
        (raw_lesung("II. Lesung", "3", DATUM), Doktyp.REDEPROTOKOLL, "Plenarprotokoll - 20/3"),
        (AUSSCHUSSBERATUNG, Doktyp.BESCHLUSSPROTOKOLL, "Ausschuss Beschlussprotokoll - H 20/9"),
        (raw_gvbl("31", DATUM, DATUM), Doktyp.GESETZ, "Gesetz- und Verordnungsblatt Nr. 31/2026"),
        (raw_gvbl("31", DATUM, DATUM, erlaeuterung="Berichtigung"), Doktyp.BERICHTIGUNG, "Gesetz- und Verordnungsblatt Nr. 31/2026"),
        (raw_gvbl("31", DATUM, DATUM, erlaeuterung="Druckfehlerberichtigung"), Doktyp.BERICHTIGUNG, "Gesetz- und Verordnungsblatt Nr. 31/2026"),
        (
            raw_gvbl("31", DATUM, DATUM) | {"drucksachentyp": [{"main": "Bekanntmachung (Gesetz- und Verordnungsblatt)"}]},
            Doktyp.SONSTIG,
            "Gesetz- und Verordnungsblatt Nr. 31/2026",
        ),
    ],
)
def test__doktyp_and_titel(raw: dict[str, Any], doktyp: Doktyp, titel: str) -> None:
    """Every kind of document gets the right Doktyp and a meaningful Titel."""
    vorgang = make_vorgang(raw_entwurf("01.10.2026"), raw)
    position = vorgang.positionen[1]

    assert get_doktyp(position=position, pdf=position.pdfs[0]) == doktyp
    assert get_titel(vorgang=vorgang, position=position, pdf=position.pdfs[0]) == titel


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (raw_entwurf(), ["Christlich Demokratische Union Deutschlands (CDU)", "Sozialdemokratische Partei Deutschlands (SPD)"]),
        (raw_entwurf(urheber=["Neue Fraktion"]), ["Neue Fraktion"]),
        (raw_entwurf(typ="Vorlage zur Beschlussfassung (Gesetzentwurf)", urheber=None), ["Landesregierung"]),
        (AUSSCHUSSBERATUNG, ["Hauptausschuss"]),
        (raw_lesung("I. Lesung", "2", DATUM), []),
    ],
)
def test__get_autoren(raw: dict[str, Any], expected: list[str]) -> None:
    """Short names of Fraktionen are replaced, and the Senat is the Autor of a Vorlage."""
    assert [autor.organisation for autor in get_autoren(position=make_position(raw))] == expected


@pytest.mark.parametrize(
    ("erlaeuterung", "expected"),
    [
        ("Beschlussempfehlung des Ausschusses für Kultur, Engagement und Medien vom 31. August 2026", "Ausschuss für Kultur, Engagement und Medien"),
        ("Beschlussempfehlung des Hauptausschusses vom 2. Dezember 2026", "Hauptausschuss"),
        ("Dringliche Beschlussempfehlung", "Hauptausschuss"),
        (None, "Hauptausschuss"),
    ],
)
def test__get_ausschuss__of_beschlussempfehlung(erlaeuterung: str | None, expected: str) -> None:
    """The Ausschuss named in the Erläuterung takes precedence over the Urheber."""
    fields = {"erlaeuterung": erlaeuterung} if erlaeuterung else {}
    raw = raw_drucksache("Beschlussempfehlung", "0020", DATUM, urheber=["Hauptausschuss"], **fields)

    assert get_ausschuss(position=make_position(raw)) == expected


def test__is_federfuehrend() -> None:
    """The marker is part of the name and gets removed from it."""
    position = make_position(AUSSCHUSSBERATUNG)

    assert is_federfuehrend(position=position)
    assert get_ausschuss(position=position) == "Hauptausschuss"
    assert not is_federfuehrend(position=make_position(raw_ausschussberatung("Hauptausschuss", "h", "9", DATUM)))


def test__build_dokument(caches: DokumentCaches) -> None:
    """Cached results are used if available."""
    vorgang = make_vorgang(raw_entwurf())
    position = vorgang.positionen[0]
    pdf = position.pdfs[0]
    cache = caches.get(art=position.art, pdf=pdf)

    assert build_dokument(vorgang=vorgang, position=position, pdf=pdf, cache=cache) is None

    fill_caches(caches=caches, vorgang=vorgang)
    dokument = build_dokument(vorgang=vorgang, position=position, pdf=pdf, cache=cache)
    assert dokument is not None
    assert (dokument.kurztitel, dokument.zusammenfassung) == (UNSET, UNSET)
    assert dokument.zp_modifiziert == dokument.zp_referenz == datetime(2026, 11, 1, tzinfo=UTC)
    assert (dokument.drucksnr, dokument.link) == ("20/0016", pdf.url)

    cache[Key.SHORT_TITEL] = "Kurz"
    cache[Key.SUMMARY] = "Summary"
    cache[Key.LAST_MODIFIED] = datetime(2026, 11, 2, tzinfo=UTC)
    dokument = build_dokument(vorgang=vorgang, position=position, pdf=pdf, cache=cache)
    assert dokument is not None
    assert dokument.kurztitel == "Kurz"
    assert dokument.zp_modifiziert == datetime(2026, 11, 2, tzinfo=UTC)
    assert dokument.to_dict()["zusammenfassung"] == [{"inhalt": "Summary", "typ": "full-llm"}]


def test__cached_summary_of_protokoll_is_not_used(caches: DokumentCaches) -> None:
    """It is about another Vorgang in most cases. The Volltext is still part of the document."""
    vorgang = make_vorgang(raw_entwurf(), raw_ausschussberatung("Hauptausschuss", "h", "3", "11.11.2026"), raw_lesung("I. Lesung", "2", "12.11.2026"))
    fill_caches(caches=caches, vorgang=vorgang)

    for position in vorgang.positionen[1:]:
        for pdf in position.pdfs:
            cache = caches.get(art=position.art, pdf=pdf)
            cache[Key.SUMMARY] = "Summary"
            dokument = build_dokument(vorgang=vorgang, position=position, pdf=pdf, cache=cache)

            assert dokument is not None
            assert dokument.zusammenfassung is UNSET
            assert dokument.volltext == f"Text of {pdf.url}"
