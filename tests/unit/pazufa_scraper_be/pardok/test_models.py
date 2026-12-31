from datetime import UTC, datetime

import pytest

from pazufa_scraper_be.pardok import DokArt, Pdf, ProtokollTyp
from pazufa_scraper_be.pardok.api_client.models import VorgangDocumentUnterlagenItemPdfUrlItem as PdfUrlItem
from pazufa_scraper_be.pardok.models import clean_titel, select_pdfs
from tests.unit.pazufa_scraper_be.helpers import (
    BASE_URL,
    make_position,
    make_vorgang,
    raw_ausschussberatung,
    raw_drucksache,
    raw_entwurf,
    raw_gvbl,
    raw_lesung,
    raw_position,
)


def test__position__parses_all_fields() -> None:
    """Every field of the API ends up at the right place."""
    raw = raw_gvbl(heft="31", datum="01.12.2026", verkuendet="05.12.2026", id_="D-7") | {
        "erlaeuterung": [{"main": "Anhörung^Lzum Thema"}],
        "dseit": [{"anfangsseite": "3", "endseite": "5"}],
    }

    position = make_position(raw)

    assert (position.id, position.art, position.typ) == ("D-7", DokArt.GVBl, "Gesetz- und Verordnungsblatt")
    assert (position.heft, position.jahrgang, position.drucksnr) == ("31", "2026", "31/2026")
    assert position.datum == datetime(2026, 12, 1, tzinfo=UTC)
    assert position.verkuendet == datetime(2026, 12, 5, tzinfo=UTC)
    assert position.aktualisiert.isoformat() == "2026-11-04T09:31:20+01:00"
    assert position.erlaeuterung == "Anhörung zum Thema"
    assert (position.seite_von, position.seite_bis) == ("3", "5")


def test__position__announced_meeting_is_valid() -> None:
    """Meetings to come have neither date nor number nor PDF, only a placeholder as URL."""
    raw = raw_position(art="A", typ="Ausschussberatung", urheber=["Hauptausschuss"])
    raw["pdf_url"] = [{"main": "https://pardok.example/starweb/adis/citat"}]

    position = make_position(raw)

    assert (position.datum, position.drucksnr, position.pdfs) == (None, None, ())


def test__position__missing_required_field_raises() -> None:
    """Broken data is not ignored silently."""
    raw = raw_entwurf()
    del raw["wahlperiode"]

    with pytest.raises(ValueError, match="wahlperiode"):
        make_position(raw)


@pytest.mark.parametrize(
    ("stem", "expected"),
    [("g26341060", "34/2026, S. 1060"), ("g26340093", "34/2026, S. 93"), ("g26340710-2", "34/2026, S. 710-2"), ("anlage", "34/2026")],
)
def test__drucksnr__of_gesetz_contains_the_page(stem: str, expected: str) -> None:
    """Otherwise, the backend would merge all Gesetze of an issue into one document."""
    raw = raw_gvbl("34", "18.09.2026", "30.09.2026") | {"pdf_url": [{"main": f"{BASE_URL}/gvbl/{stem}.pdf"}]}

    assert make_position(raw).drucksnr == expected


def test__drucksnr__of_ausschussprotokoll_contains_the_ausschuss() -> None:
    """Every Ausschuss has a Protokoll with number 34, they must not be confused."""
    assert make_position(raw_ausschussberatung("Innenausschuss", "iso", "34", "01.11.2026")).drucksnr == "ISO 20/34"
    assert make_position(raw_lesung("I. Lesung", "34", "01.11.2026")).drucksnr == "20/34"


def test__vorgang__sorts_positionen() -> None:
    """The API delivers the newest first. On the same day the id decides, but an Änderungsantrag precedes the Lesung."""
    vorgang = make_vorgang(
        raw_ausschussberatung("Hauptausschuss", "h", "9", "01.12.2026", id_="D-9") | {"datum": []},
        raw_drucksache("Änderungsantrag", "0016-1", "12.11.2026", id_="D-100"),
        raw_lesung("II. Lesung", "3", "12.11.2026", id_="D-99"),
        raw_drucksache("Beschlussempfehlung", "0020", "12.11.2026", id_="D-98"),
        raw_entwurf(id_="D-2"),
    )

    assert [position.id for position in vorgang.positionen] == ["D-2", "D-100", "D-98", "D-99", "D-9"]
    assert vorgang.entwurf == vorgang.positionen[0]
    assert vorgang.schlagworte == ("Kultur", "Bibliothek")


def test__vorgang__serialization_does_not_depend_on_order_of_delivery() -> None:
    """Otherwise, unchanged Vorgänge would look changed."""
    raws = [raw_entwurf(), raw_lesung("I. Lesung", "2", "12.11.2026")]

    assert make_vorgang(*raws).model_dump_json() == make_vorgang(*reversed(raws)).model_dump_json()


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Gesetz A", "Gesetz A"),
        ("Gesetz A^L<Erstes Änderungsgesetz>", "Gesetz A (Erstes Änderungsgesetz)"),
        ("Gesetz A (Erstes Änderungsgesetz) <Erstes Änderungsgesetz>", "Gesetz A (Erstes Änderungsgesetz)"),
        ("Gesetz A <Gesetz B> <Erstes Änderungsgesetz>", "Gesetz A (Gesetz B) (Erstes Änderungsgesetz)"),
        ("Gesetz A <Erstes Änderungsgesetz> vom 1.3.2001", "Gesetz A (Erstes Änderungsgesetz) vom 1.3.2001"),
    ],
)
def test__clean_titel(raw: str, expected: str) -> None:
    """Line breaks and repeated official titles are removed."""
    assert clean_titel(raw) == expected


def _pdf_entry(path: str, typ: str | None = None) -> PdfUrlItem:
    return PdfUrlItem.from_dict({"main": f"{BASE_URL}/{path}"} | ({"t": typ} if typ else {}))


class TestSelectPdfs:
    """Tests for select_pdfs."""

    def test_plenarprotokoll_only_uses_wortprotokoll(self) -> None:
        """The Beschlüsse of the entire Sitzung belong to other Vorgänge."""
        entries = [_pdf_entry("PlenarPr/p20-3bs0012.pdf", "Beschluss"), _pdf_entry("PlenarPr/p20-3-wp.pdf", "Wort"), _pdf_entry("PlenarPr/p20-3-ip.pdf")]

        assert select_pdfs(art=DokArt.PlPr, entries=entries) == (Pdf(url=f"{BASE_URL}/PlenarPr/p20-3-wp.pdf", protokoll_typ=ProtokollTyp.Wort),)

    def test_ausschussprotokoll_uses_final_version_of_every_typ(self) -> None:
        """Preliminary versions are only used as long as there is no final one."""
        entries = [
            _pdf_entry("AusschussPr/h/h20-3-wp-vorab.pdf", "Wort"),
            _pdf_entry("AusschussPr/h/h20-3-ip-vorab.pdf", "Inhalt"),
            _pdf_entry("AusschussPr/h/h20-3-ip.pdf", "Inhalt"),
            _pdf_entry("AusschussPr/h/h20-3-bp.pdf"),
        ]

        pdfs = select_pdfs(art=DokArt.APr, entries=entries)

        assert [pdf.path.name for pdf in pdfs] == ["h20-3-bp", "h20-3-ip", "h20-3-wp-vorab"]
        assert [pdf.protokoll_typ for pdf in pdfs] == [ProtokollTyp.Beschluss, ProtokollTyp.Inhalt, ProtokollTyp.Wort]

    def test_drucksache_only_uses_document_itself(self) -> None:
        """Further files are attachments."""
        entries = [_pdf_entry("DruckSachen/d20-0100 a.pdf"), _pdf_entry("DruckSachen/Band1.pdf")]

        assert [pdf.url for pdf in select_pdfs(art=DokArt.Drs, entries=entries)] == [f"{BASE_URL}/DruckSachen/d20-0100%20a.pdf"]


def test__dokumentart_in_lower_case() -> None:
    """PARDOK uses it once, in V-1937."""
    assert make_position(raw_position(art="g")).art == DokArt.GVBl
