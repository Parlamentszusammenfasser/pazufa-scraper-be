"""API independent model of a Vorgang.

Everything that is peculiar to the answers of the PARDOK API is handled in the ``from_api`` methods, the rest of the package only knows these models.
"""

import re
from collections.abc import Sequence
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import PurePosixPath
from typing import Protocol, Self
from urllib.parse import quote, unquote, urlsplit
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, field_serializer

from pazufa_scraper_be.pardok.api_client.models import (
    PlenarprotokollDocument,
    VorgangDocument,
    VorgangDocumentUnterlagenItem,
    VorgangDocumentUnterlagenItemAktualisiertItem,
    VorgangDocumentUnterlagenItemPdfUrlItem,
)
from pazufa_scraper_be.pardok.api_client.types import Unset

BERLIN = ZoneInfo("Europe/Berlin")


class DokArt(StrEnum):
    """Kind of publication a Position refers to."""

    Drs = "Drs"
    PlPr = "PlPr"
    APr = "APr"
    GVBl = "GVBl"

    @property
    def label(self: Self) -> str:
        """Human readable name."""
        return _DOK_ART_LABELS[self]


_DOK_ART_LABELS = {
    DokArt.Drs: "Drucksache",
    DokArt.PlPr: "Plenarprotokoll",
    DokArt.APr: "Ausschussprotokoll",
    DokArt.GVBl: "Gesetz- und Verordnungsblatt",
}

# NOTE: E.g. g26341060 is page 1060 of issue 34 in 2026. If several Gesetze start on the same page, they are numbered, e.g. g06260710-2.
_GVBL_PAGE_PATTERN = re.compile(r"g\d{4}0*(\d+(?:[-_]\d+)?)")

_API_DOKUMENTART = {"D": DokArt.Drs, "P": DokArt.PlPr, "A": DokArt.APr, "G": DokArt.GVBl}


class DokTyp(StrEnum):
    """Values of ``drucksachentyp`` this package treats specially. Other values are allowed and kept as they are."""

    Antrag = "Antrag"
    Antrag_Gesetzentwurf = "Antrag (Gesetzentwurf)"
    Vorlage_Gesetzentwurf = "Vorlage zur Beschlussfassung (Gesetzentwurf)"
    Vorlage_Gesetzentwurf_Ergaenzung = "Vorlage zur Beschlussfassung (Gesetzentwurf/Ergänzung)"
    Aenderungsantrag = "Änderungsantrag"
    Beschlussempfehlung = "Beschlussempfehlung"
    Behandlung_im_Plenum = "Behandlung im Plenum"
    Lesung_I = "I. Lesung"
    Lesung_II = "II. Lesung"
    Lesung_III = "III. Lesung"
    Lesung_I_und_II = "I. und II. Lesung"
    Ausschussberatung = "Ausschussberatung"
    GVBl = "Gesetz- und Verordnungsblatt"
    Bekanntmachung_GVBl = "Bekanntmachung (Gesetz- und Verordnungsblatt)"
    Neufassung = "Neufassung"


LESUNGEN = frozenset({DokTyp.Lesung_I, DokTyp.Lesung_II, DokTyp.Lesung_III, DokTyp.Lesung_I_und_II})
VORLAGEN_DES_SENATS = frozenset({DokTyp.Vorlage_Gesetzentwurf, DokTyp.Vorlage_Gesetzentwurf_Ergaenzung})


class Beratungsstand(StrEnum):
    """Outcome of a debate in the Plenum."""

    Angenommen = "Angenommen"
    Abgelehnt = "Abgelehnt"
    Zurueckgezogen = "Zurückgezogen"
    Vertagt = "Vertagt"


class ProtokollTyp(StrEnum):
    """Variants of a Protokoll. Values are the abbreviations used in the file names."""

    Beschluss = "bp"
    Inhalt = "ip"
    Wort = "wp"


_API_PROTOKOLL_TYP = {"Beschluss": ProtokollTyp.Beschluss, "Inhalt": ProtokollTyp.Inhalt, "Wort": ProtokollTyp.Wort}

_VORAB_SUFFIX = "-vorab"


class _Model(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Pdf(_Model):
    """A PDF file. Several Positionen, even of different Vorgänge, can refer to the same one."""

    url: str
    protokoll_typ: ProtokollTyp | None = None

    @property
    def path(self: Self) -> PurePosixPath:
        """Path of the file within the URL, without file extension."""
        return PurePosixPath(unquote(urlsplit(self.url).path)).with_suffix("")

    @property
    def is_vorab(self: Self) -> bool:
        """Whether this is a preliminary version that gets replaced later."""
        return self.path.name.endswith(_VORAB_SUFFIX)


class Position(_Model):
    """A step of a Vorgang documented by PARDOK, e.g. a Lesung on some pages of a Plenarprotokoll.

    It has its own id and refers to PDFs, but is not itself a document: a PDF can be shared by many Positionen.

    Attributes:
        is_entwurf: Whether the document is a Gesetzentwurf, i.e. carries the Titel of the Vorgang.
        belongs_to: Id of a later Position whose Station gets the documents. PARDOK does not know this, it is only set by a correction.
    """

    id: str
    art: DokArt
    typ: str | None = None
    wahlperiode: int
    nummer: str | None = None
    datum: datetime | None = None
    aktualisiert: datetime
    urheber: tuple[str, ...] = ()
    erlaeuterung: str | None = None
    beratungsstand: frozenset[Beratungsstand] = frozenset()
    seite_von: str | None = None
    seite_bis: str | None = None
    jahrgang: str | None = None
    heft: str | None = None
    verkuendet: datetime | None = None
    pdfs: tuple[Pdf, ...] = ()
    is_entwurf: bool = False
    belongs_to: str | None = None

    @classmethod
    def from_api(cls, unterlage: VorgangDocumentUnterlagenItem, beratungsstand: frozenset[Beratungsstand] = frozenset()) -> Self:
        """Create a Position from an entry in ``unterlagen`` of a Vorgang.

        Args:
            unterlage: Entry as delivered by the API.
            beratungsstand: Outcomes of this Position. The API only offers them as filter, so they have to be queried separately.
        """
        art = _API_DOKUMENTART[_required(name="dokumentart", entries=unterlage.dokumentart).upper()]
        typ = _first(unterlage.drucksachentyp)
        seiten = next(iter(unterlage.dseit or []), None)

        return cls(
            id=get_id(unterlage),
            art=art,
            typ=typ,
            wahlperiode=int(_required(name="wahlperiode", entries=unterlage.wahlperiode)),
            nummer=_first(unterlage.dokumentnummer),
            datum=_parse_date(_first(unterlage.datum)),
            aktualisiert=_parse_timestamp(unterlage.aktualisiert),
            urheber=tuple(get_texts(unterlage.urheber_koerperschaft)),
            erlaeuterung=" ".join(get_texts(unterlage.erlaeuterung)) or None,
            beratungsstand=beratungsstand,
            seite_von=(seiten.anfangsseite or None) if seiten else None,
            seite_bis=(seiten.endseite or None) if seiten else None,
            jahrgang=_first(unterlage.jahrgang),
            heft=_first(unterlage.heftnummer),
            verkuendet=_parse_date(_first(unterlage.verkuendungsdatum)),
            pdfs=select_pdfs(art=art, entries=unterlage.pdf_url or []),
            is_entwurf=art == DokArt.Drs and is_gesetzentwurf(typ=typ),
        )

    @field_serializer("beratungsstand")
    def _serialize_beratungsstand(self: Self, value: frozenset[Beratungsstand]) -> list[str]:
        # NOTE: The order of a set differs between runs, but equal Positionen have to be serialized equally.
        return sorted(value)

    @property
    def is_protokoll(self: Self) -> bool:
        """Whether the document covers an entire Sitzung, so most of it is about other Vorgänge."""
        return self.art in (DokArt.PlPr, DokArt.APr)

    @property
    def drucksnr(self: Self) -> str | None:
        """Number to cite the document.

        Every Ausschuss counts its Protokolle on its own, so they get the abbreviation of the Ausschuss as prefix, e.g. ``ISO 19/34``. Without it, the
        backend would merge Protokolle that different Ausschüsse published on the same day. For the same reason, a Gesetz gets its page in the Gesetz-
        und Verordnungsblatt, e.g. ``34/2026, S. 1060``. An issue contains several Gesetze, each with its own PDF.
        """
        # TODO(se-jaeger): Submit the plain numbers, e.g. ``19/34`` and ``34/2026``, as soon as the backend does not merge different documents
        # anymore, only because they have the same number, typ and date (see ``dokument_merge_candidates``). Prefix and page are only a workaround.
        match self.art:
            case DokArt.GVBl:
                if not self.heft or not self.jahrgang:
                    return None

                page = _GVBL_PAGE_PATTERN.fullmatch(self.pdfs[0].path.stem) if self.pdfs else None
                return f"{self.heft}/{self.jahrgang}" + (f", S. {page[1]}" if page else "")

            case DokArt.APr if self.nummer and self.pdfs:
                return f"{self.pdfs[0].path.parent.name.upper()} {self.wahlperiode}/{self.nummer}"

            case _:
                return f"{self.wahlperiode}/{self.nummer}" if self.nummer else None

    @property
    def sort_key(self: Self) -> tuple[datetime, bool, int]:
        """Chronological order.

        Positionen of the same day are ordered by id, i.e. as they were entered into PARDOK. Only an Änderungsantrag comes first, because it always
        precedes the Lesung it was debated in, but is often entered later.
        """
        date = self.verkuendet or self.datum or datetime.max.replace(tzinfo=UTC)
        return date, self.typ != DokTyp.Aenderungsantrag, int(self.id.rpartition("-")[-1])


class GesetzVorgang(_Model):
    """A legislative process with its Positionen in chronological order."""

    id: str
    typ: str
    wahlperiode: int
    titel: str
    schlagworte: tuple[str, ...] = ()
    positionen: tuple[Position, ...] = ()

    @classmethod
    def from_api(cls, document: VorgangDocument, beratungsstaende: dict[str, frozenset[Beratungsstand]] | None = None) -> Self:
        """Create a Vorgang from an answer of ``/vorgang``.

        Args:
            document: Vorgang as delivered by the API.
            beratungsstaende: Outcomes by id of the Position.
        """
        beratungsstaende = beratungsstaende or {}
        deskriptoren = document.vorgangsdeskriptor or []
        schlagworte = [entry.deskriptor for entry in [*deskriptoren, *(document.nebeneintrag or [])]]
        positionen = [
            Position.from_api(unterlage=unterlage, beratungsstand=beratungsstaende.get(get_id(unterlage), frozenset()))
            for unterlage in document.unterlagen or []
        ]
        positionen.sort(key=lambda position: position.sort_key)

        return cls(
            id=get_id(document),
            typ=_required(name="vorgangstyp", entries=document.vorgangstyp),
            wahlperiode=int(_required(name="wahlperiode", entries=document.wahlperiode)),
            titel=clean_titel(deskriptoren[0].titel or ""),
            schlagworte=tuple(dict.fromkeys(schlagwort for schlagwort in schlagworte if schlagwort)),
            positionen=_ensure_entwurf(positionen=positionen),
        )

    @property
    def entwurf(self: Self) -> Position | None:
        """The initial Gesetzentwurf."""
        return next((position for position in self.positionen if position.is_entwurf), None)


def is_gesetzentwurf(typ: str | None) -> bool:
    """Whether the typ of a Drucksache stands for a Gesetzentwurf, including variants PARDOK could introduce."""
    return "gesetzentwurf" in (typ or "").lower()


def is_lesung(typ: str | None) -> bool:
    """Whether the typ stands for a Lesung. Only Gesetze have them."""
    return re.search(r"\bLesung\b", typ or "", flags=re.IGNORECASE) is not None


def _ensure_entwurf(positionen: list[Position]) -> tuple[Position, ...]:
    """Mark the first Drucksache as Gesetzentwurf if there is none by typ, e.g. for a Volksbegehren that starts with an Unterrichtung."""
    if not any(position.is_entwurf for position in positionen):
        for index, position in enumerate(positionen):
            if is_lesung(typ=position.typ):
                break

            if position.art == DokArt.Drs and position.typ not in (DokTyp.Beschlussempfehlung, DokTyp.Aenderungsantrag):
                return (*positionen[:index], position.model_copy(update={"is_entwurf": True}), *positionen[index + 1 :])

    return tuple(positionen)


def select_pdfs(art: DokArt, entries: list[VorgangDocumentUnterlagenItemPdfUrlItem]) -> tuple[Pdf, ...]:
    """Select the PDFs that belong to a Position.

    - Entries without a file are placeholders for a PDF that is not published yet.
    - Plenarprotokoll: only the Wortprotokoll. The API also lists the Beschlüsse of the entire Sitzung, which mostly belong to other Vorgänge.
    - Ausschussprotokoll: one PDF per Protokolltyp, preferring the final over the preliminary version.
    - Others: only the first one, which is the document itself. The rest are attachments, e.g. the volumes of the Haushaltsplan.
    """
    pdfs = [
        Pdf(url=quote(url, safe=":/%"), protokoll_typ=_get_protokoll_typ(url=url, typ=entry.t or ""))
        for entry in entries
        if (url := entry.main or "").lower().endswith(".pdf")
    ]

    match art:
        case DokArt.PlPr:
            return tuple(pdf for pdf in pdfs if pdf.path.name.endswith(f"-{ProtokollTyp.Wort}"))[:1]

        case DokArt.APr:
            by_typ: dict[ProtokollTyp | None, Pdf] = {}
            for pdf in sorted(pdfs, key=lambda pdf: pdf.is_vorab):
                by_typ.setdefault(pdf.protokoll_typ, pdf)

            order = list(ProtokollTyp)
            return tuple(sorted(by_typ.values(), key=lambda pdf: order.index(pdf.protokoll_typ) if pdf.protokoll_typ else len(order)))

        case _:
            return tuple(pdfs[:1])


def _get_protokoll_typ(url: str, typ: str) -> ProtokollTyp | None:
    """Return the typ given by the API. It is missing for some files, but their names end with it, e.g. ``h19-105-bp.pdf``."""
    if protokoll_typ := _API_PROTOKOLL_TYP.get(typ):
        return protokoll_typ

    match = re.search(r"-(bp|ip|wp)(-vorab)?\.pdf$", url, flags=re.IGNORECASE)
    return ProtokollTyp(match[1].lower()) if match else None


def clean_text(text: str) -> str:
    """Replace the line breaks of PARDOK, delivered as literal ``^L``, and collapse whitespace."""
    return " ".join(text.replace("^L", " ").split())


def clean_titel(titel: str) -> str:
    """Clean a Titel and drop the official title in angle brackets if it only repeats what is already there.

    Any other angle brackets are replaced, because the backend rejects everything that looks like HTML.
    """
    text = clean_text(titel)
    match = re.fullmatch(r"(?P<titel>.+?)\s*<(?P<amtlich>[^<>]+)>", text)
    if match and match["amtlich"] in match["titel"]:
        text = match["titel"]

    return text.replace("<", "(").replace(">", ")")


class _Entry(Protocol):
    """Nearly every value of the API is a list of such objects. The generator creates an own class for each of them."""

    main: str | Unset


def get_id(document: VorgangDocument | PlenarprotokollDocument | VorgangDocumentUnterlagenItem) -> str:
    """Return the id of an entity."""
    return _required(name="id", entries=document.id)


def get_texts(entries: Sequence[_Entry] | Unset) -> list[str]:
    """Return all non-empty values of a field."""
    return [text for entry in entries or [] if (text := clean_text(entry.main or ""))]


def _first(entries: Sequence[_Entry] | Unset) -> str | None:
    return next(iter(get_texts(entries)), None)


def _required(name: str, entries: Sequence[_Entry] | Unset) -> str:
    value = _first(entries)
    if value is None:
        msg = f"Missing required field '{name}'."
        raise ValueError(msg)

    return value


def _parse_date(value: str | None) -> datetime | None:
    return datetime.strptime(value, "%d.%m.%Y").replace(tzinfo=UTC) if value else None


def _parse_timestamp(entries: list[VorgangDocumentUnterlagenItemAktualisiertItem] | Unset) -> datetime:
    if not entries:
        msg = "Missing required field 'aktualisiert'."
        raise ValueError(msg)

    # NOTE: ``D`` is no attribute because of a bug of the generator, see scripts/generate_pardok_client.py.
    return datetime.strptime(f"{entries[0]['D']} {entries[0].t}", "%Y %m %d %H:%M:%S").replace(tzinfo=BERLIN)
