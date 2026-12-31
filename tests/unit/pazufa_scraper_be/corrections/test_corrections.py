"""Tests for the corrections per Wahlperiode."""

from datetime import UTC, datetime
from typing import Any

import pytest

from pazufa_scraper_be.corrections import CORRECTIONS, Correction, DropPosition, DropVorgang, ReplaceValue, apply_corrections, get_corrections
from pazufa_scraper_be.corrections.ausschuss_names import FULL_AUSSCHUSS_NAMES
from pazufa_scraper_be.corrections.broken_links import REPAIR_GVBL_NAMES, REPAIR_LINKS, REPAIR_PROTOKOLL_NAMES
from pazufa_scraper_be.corrections.missing_links import LINK_PLENARPROTOKOLLE
from pazufa_scraper_be.corrections.outcome_from_remark import OUTCOME_FROM_REMARK
from pazufa_scraper_be.pardok import Beratungsstand, DokArt, GesetzVorgang, Pdf
from pazufa_scraper_be.pardok.models import ProtokollTyp
from pazufa_scraper_be.pipeline.steps.build_vorgang.dokument import get_ausschuss, is_federfuehrend
from tests.unit.pazufa_scraper_be.helpers import make_vorgang, raw_ausschussberatung, raw_drucksache, raw_entwurf, raw_lesung


@pytest.fixture
def vorgang() -> GesetzVorgang:
    """Return a Vorgang with three Positionen."""
    return make_vorgang(
        raw_entwurf(id_="D-1", datum="01.11.2026"),
        raw_lesung("I. Lesung", "2", "12.11.2026", id_="D-2"),
        raw_ausschussberatung("Hauptausschuss", "h", "3", "20.12.2026", id_="D-3"),
        id_="V-1",
    )


def _drop(**kwargs: str) -> DropPosition:
    return DropPosition(**({"vorgang_id": "V-1", "position_id": "D-3", "reason": "Test"} | kwargs))


def _replace_date(wrong: datetime, **kwargs: Any) -> ReplaceValue:  # noqa: ANN401
    values: dict[str, Any] = {"vorgang_id": "V-1", "position_id": "D-3", "reason": "Test", "field": "datum", "right": datetime(2026, 11, 5, tzinfo=UTC)}
    return ReplaceValue(wrong=wrong, **(values | kwargs))


def test__drop_position(vorgang: GesetzVorgang) -> None:
    """Only the given Position is left out."""
    result = apply_corrections(vorgaenge=[vorgang], corrections=[_drop()])

    assert [position.id for position in result.vorgaenge[0].positionen] == ["D-1", "D-2"]
    assert result.corrected_ids == ["V-1"]
    assert result.notices == []
    assert len(vorgang.positionen) == 3


def test__replace_value_restores_the_order(vorgang: GesetzVorgang) -> None:
    """A corrected date can move the Position."""
    result = apply_corrections(vorgaenge=[vorgang], corrections=[_replace_date(wrong=datetime(2026, 12, 20, tzinfo=UTC))])

    assert [position.id for position in result.vorgaenge[0].positionen] == ["D-1", "D-3", "D-2"]
    assert result.vorgaenge[0].positionen[1].datum == datetime(2026, 11, 5, tzinfo=UTC)


def test__drop_vorgang(vorgang: GesetzVorgang) -> None:
    """Other Vorgänge are not affected."""
    other = make_vorgang(raw_entwurf(), id_="V-2")

    result = apply_corrections(vorgaenge=[vorgang, other], corrections=[DropVorgang(vorgang_id="V-1", reason="Test"), _drop()])

    assert result.vorgaenge == [other]
    assert result.notices == []


@pytest.mark.parametrize(
    ("remark", "expected"),
    [
        ("Annahme", {Beratungsstand.Angenommen}),
        ("Zusammen beraten mit: Drs 15/1 u. 15/2 Abgelehnt", {Beratungsstand.Abgelehnt}),
        ("ÄndAntr Drs 15/3694-1 wurde abgelehnt; Annahme", {Beratungsstand.Angenommen}),
        ("Die ÄndAntr Drs 11/5 wurden abgelehnt.", set()),
        ("Zurückgezogen", {Beratungsstand.Zurueckgezogen}),
        ("Vertagt", {Beratungsstand.Vertagt}),
        ("Erledigt", set()),
    ],
)
def test__outcome_from_remark(remark: str, expected: set[Beratungsstand]) -> None:
    """Only the outcome of the Gesetz counts, not the one of an Änderungsantrag."""
    lesung = raw_lesung("II. Lesung", "64", "24.02.2005", erlaeuterung=remark)
    vorgang = make_vorgang(raw_entwurf(datum="01.02.2005"), lesung)

    result = apply_corrections(vorgaenge=[vorgang], corrections=[OUTCOME_FROM_REMARK])

    assert result.vorgaenge[0].positionen[1].beratungsstand == expected
    assert result.corrected_ids == (["V-1"] if expected else [])


def test__outcome_from_remark__ignores_other_documents_and_known_outcomes() -> None:
    """A Beschlussempfehlung recommends an outcome, that is not the decision."""
    empfehlung = raw_drucksache("Beschlussempfehlung", "3", "20.02.2005", erlaeuterung="Annahme")
    lesung = raw_lesung("II. Lesung", "64", "24.02.2005", erlaeuterung="Annahme", id_="D-9")
    vorgang = make_vorgang(raw_entwurf(datum="01.02.2005"), empfehlung, lesung, beratungsstaende={"D-9": Beratungsstand.Abgelehnt})

    assert apply_corrections(vorgaenge=[vorgang], corrections=[OUTCOME_FROM_REMARK]).vorgaenge[0] is vorgang


def test__several_corrections_of_a_vorgang(vorgang: GesetzVorgang) -> None:
    """All of them are applied, other Vorgänge stay the same."""
    other = make_vorgang(raw_entwurf(), id_="V-2")
    corrections = [_drop(), _replace_date(wrong=datetime(2026, 11, 12, tzinfo=UTC), position_id="D-2")]

    result = apply_corrections(vorgaenge=[vorgang, other], corrections=corrections)

    assert [position.id for position in result.vorgaenge[0].positionen] == ["D-1", "D-2"]
    assert result.vorgaenge[0].positionen[1].datum == datetime(2026, 11, 5, tzinfo=UTC)
    assert result.vorgaenge[1] is other
    assert result.corrected_ids == ["V-1"]


@pytest.mark.parametrize(
    ("correction", "why"),
    [
        (_replace_date(wrong=datetime(2026, 12, 21, tzinfo=UTC)), "PARDOK changed 'datum'"),
        (_drop(position_id="D-9"), "does not list the Position"),
        (_drop(vorgang_id="V-9"), "does not list the Vorgang"),
    ],
)
def test__obsolete_correction_is_reported(vorgang: GesetzVorgang, correction: Correction, why: str) -> None:
    """If PARDOK changed the data, we do not touch it but want to know."""
    result = apply_corrections(vorgaenge=[vorgang], corrections=[correction])

    assert result.vorgaenge[0] is vorgang
    assert result.corrected_ids == []
    assert len(result.notices) == 1
    assert why in result.notices[0]


def test__unknown_field_is_rejected() -> None:
    """A typo is noticed as soon as the module is imported."""
    with pytest.raises(ValueError, match="no field 'date'"):
        _replace_date(wrong=datetime(2026, 12, 20, tzinfo=UTC), field="date")


def test__only_corrections_of_the_wahlperiode() -> None:
    """A Wahlperiode without own module has none."""
    assert get_corrections(wahlperiode=19) is CORRECTIONS[19]
    assert get_corrections(wahlperiode=20) == ()


@pytest.mark.parametrize("wahlperiode", CORRECTIONS)
def test__corrections_are_consistent(wahlperiode: int) -> None:
    """Every value is corrected once, to something different, and has a reason."""
    corrections = get_corrections(wahlperiode=wahlperiode)
    keys = [tuple(getattr(correction, name, None) for name in ("adapt", "vorgang_id", "position_id", "field")) for correction in corrections]

    assert len(set(keys)) == len(keys)
    assert all(correction.reason for correction in corrections)
    assert all(correction.wrong != correction.right for correction in corrections if isinstance(correction, ReplaceValue))


@pytest.mark.parametrize(
    ("path", "is_broken"),
    [
        ("citat/starweb/adis/citat/VT/18/PlenarPr/p18-081-wp.pdf", True),
        ("citatstarweb/adis/citat/VT/18/PlenarPr/p18-081-wp.pdf", True),
        ("citat/%5CVT%5C18%5CPlenarPr%5Cp18-081-wp.pdf", True),
        ("citat/VT/18/PlenarPr/p18-081-wp.pdf", False),
    ],
)
def test__broken_links_are_repaired(path: str, *, is_broken: bool) -> None:
    """The result is the usual location, other links are not touched."""
    base_url = "https://pardok.parlament-berlin.de/starweb/adis"
    vorgang = make_vorgang(raw_entwurf(datum="01.02.2021"))
    position = vorgang.positionen[0].model_copy(update={"pdfs": (Pdf(url=f"{base_url}/{path}"),)})
    vorgang = vorgang.model_copy(update={"positionen": (position,)})

    result = apply_corrections(vorgaenge=[vorgang], corrections=[REPAIR_LINKS])

    assert result.vorgaenge[0].positionen[0].pdfs[0].url == f"{base_url}/citat/VT/18/PlenarPr/p18-081-wp.pdf"
    assert result.corrected_ids == (["V-1"] if is_broken else [])


@pytest.mark.parametrize(
    ("names", "expected"),
    [
        (["ha13066.b.pdf", "ha13066.i.pdf"], ["ha13-066-bp.pdf", "ha13-066-ip.pdf"]),
        (["r13-021-w.pdf"], ["r13-021-wp.pdf"]),
        (["ha12-079-ip-auszug-12-3358.pdf"], ["ha12-079-ip.pdf"]),
        (["ainnsicho11-033-ip.pdf"], ["innsicho11-033-ip.pdf"]),
        (["ha13-066-bp.pdf"], ["ha13-066-bp.pdf"]),
        (["ha13007.b.pdf", "ha13-007-bp.pdf"], ["ha13-007-bp.pdf"]),
    ],
)
def test__names_of_protokolle_are_repaired(names: list[str], expected: list[str]) -> None:
    """The names are the usual ones, and a Protokoll linked with both names is only kept once, with its Protokolltyp."""
    base_url = "https://pardok.parlament-berlin.de/starweb/adis/citat/VT/13/AusschussPr/ha"
    vorgang = make_vorgang(raw_ausschussberatung("Hauptausschuss", "ha", "66", "20.12.1998"))
    pdfs = tuple(Pdf(url=f"{base_url}/{name}", protokoll_typ=None if name == "ha13007.b.pdf" else ProtokollTyp.Beschluss) for name in names)
    position = vorgang.positionen[0].model_copy(update={"pdfs": pdfs})
    vorgang = vorgang.model_copy(update={"positionen": (position,)})

    result = apply_corrections(vorgaenge=[vorgang], corrections=[REPAIR_PROTOKOLL_NAMES])

    repaired = result.vorgaenge[0].positionen[0].pdfs
    assert [pdf.url for pdf in repaired] == [f"{base_url}/{name}" for name in expected]
    assert all(pdf.protokoll_typ for pdf in repaired)


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("13/AusschussPr/inn/inn13067.i.pdf", "13/AusschussPr/iso/iso13-067-ip.pdf"),
        ("12/AusschussPr/d/d12-012-bp-auszug.pdf", "12/AusschussPr/uad/uad12-012-bp.pdf"),
        ("12/AusschussPr/uast/uast12-047-bp.pdf", "12/AusschussPr/uastellenplan/uastellenplan12-047-bp.pdf"),
    ],
)
def test__abbreviations_of_ausschuesse_are_repaired(path: str, expected: str) -> None:
    """Both the directory and the name of the file change."""
    base_url = "https://pardok.parlament-berlin.de/starweb/adis/citat/VT"
    vorgang = make_vorgang(raw_ausschussberatung("Ausschuss für Inneres", "inn", "67", "28.06.1999"))
    position = vorgang.positionen[0].model_copy(update={"pdfs": (Pdf(url=f"{base_url}/{path}"),)})

    result = apply_corrections(vorgaenge=[vorgang.model_copy(update={"positionen": (position,)})], corrections=[REPAIR_PROTOKOLL_NAMES])

    assert [pdf.url for pdf in result.vorgaenge[0].positionen[0].pdfs] == [f"{base_url}/{expected}"]


@pytest.mark.parametrize(("name", "expected"), [("g05420734_1.pdf", "g05420734-1.pdf"), ("g05420734.pdf", "g05420734.pdf")])
def test__names_of_gesetzblaetter_are_repaired(name: str, expected: str) -> None:
    """Only the number at the end of the name is separated differently."""
    base_url = "https://pardok.parlament-berlin.de/starweb/adis/citat/VT/15/gvbl"
    vorgang = make_vorgang(raw_entwurf())
    position = vorgang.positionen[0].model_copy(update={"art": DokArt.GVBl, "pdfs": (Pdf(url=f"{base_url}/{name}"),)})

    result = apply_corrections(vorgaenge=[vorgang.model_copy(update={"positionen": (position,)})], corrections=[REPAIR_GVBL_NAMES])

    assert [pdf.url for pdf in result.vorgaenge[0].positionen[0].pdfs] == [f"{base_url}/{expected}"]


@pytest.mark.parametrize(
    ("wahlperiode", "nummer", "expected"),
    [(11, "37", "11/PlenarPr/p11-037.pdf"), (12, "83", "12/PlenarPr/p12083.pdf"), (14, "7", "14/PlenarPr/p14007.pdf"), (12, None, None)],
)
def test__plenarprotokolle_are_linked(wahlperiode: int, nummer: str | None, expected: str | None) -> None:
    """The address is derived from the number of the Sitzung. Without one, there is still no link."""
    vorgang = make_vorgang(raw_lesung("I. Lesung", "2", "30.03.1995"))
    position = vorgang.positionen[0].model_copy(update={"wahlperiode": wahlperiode, "nummer": nummer, "pdfs": ()})

    result = apply_corrections(vorgaenge=[vorgang.model_copy(update={"positionen": (position,)})], corrections=[LINK_PLENARPROTOKOLLE])

    base_url = "https://pardok.parlament-berlin.de/starweb/adis/citat/VT"
    assert [pdf.url for pdf in result.vorgaenge[0].positionen[0].pdfs] == ([f"{base_url}/{expected}"] if expected else [])


def test__linked_plenarprotokolle_are_kept() -> None:
    """A link of PARDOK is never replaced."""
    vorgang = make_vorgang(raw_lesung("I. Lesung", "2", "12.11.2026"))

    result = apply_corrections(vorgaenge=[vorgang], corrections=[LINK_PLENARPROTOKOLLE])

    assert vorgang.positionen[0].pdfs
    assert result.vorgaenge == [vorgang]


@pytest.mark.parametrize(
    ("urheber", "expected", "is_leading"),
    [
        ("AWiBetr", "Ausschuss für Wirtschaft und Betriebe", False),
        ("AWiBetr f", "Ausschuss für Wirtschaft und Betriebe", True),
        ("UA Theater (AHaupt)", "Unterausschuss Theater [Hauptausschuss]", False),
        ("Ausschuss für Inneres", "Ausschuss für Inneres", False),
    ],
)
def test__abbreviated_names_of_ausschuesse_are_replaced(urheber: str, expected: str, *, is_leading: bool) -> None:
    """The Ausschuss is recognized, and it is still known whether it is the leading one."""
    vorgang = make_vorgang(raw_ausschussberatung(urheber, "wb", "18", "04.05.1998"))

    result = apply_corrections(vorgaenge=[vorgang], corrections=[FULL_AUSSCHUSS_NAMES])

    position = result.vorgaenge[0].positionen[0]
    assert get_ausschuss(position=position) == expected
    assert is_federfuehrend(position=position) == is_leading
