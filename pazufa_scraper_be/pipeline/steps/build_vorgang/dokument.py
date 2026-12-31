"""Build the documents for the backend from a PDF and the Position referring to it."""

import re

from pazufa_corelib.api_client.models import Autor, Doktyp, Dokument, DokumentHash, HashStrategy, Mime, Zusammenfassungstupel
from pazufa_corelib.api_client.types import UNSET
from pazufa_corelib.normalization import hash_bytes, hash_text

from pazufa_scraper_be.cache import Cache, Key
from pazufa_scraper_be.constants import FRAKTIONEN, LANDESREGIERUNG
from pazufa_scraper_be.pardok import DokArt, DokTyp, GesetzVorgang, Pdf, Position, ProtokollTyp
from pazufa_scraper_be.pardok.models import VORLAGEN_DES_SENATS

_FEDERFUEHREND_PATTERN = re.compile(r"\s*\(federführend\)", flags=re.IGNORECASE)
_BESCHLUSSEMPFEHLUNG_PATTERN = re.compile(r"^Beschlussempfehlung des (?P<name>.+?) vom\b", flags=re.IGNORECASE)
_GENITIV_AUSSCHUSS_PATTERN = re.compile(r"(ausschuss)es\b", flags=re.IGNORECASE)

_PROTOKOLL_DOKTYP = {
    ProtokollTyp.Beschluss: Doktyp.BESCHLUSSPROTOKOLL,
    ProtokollTyp.Inhalt: Doktyp.INHALTSPROTOKOLL,
    ProtokollTyp.Wort: Doktyp.REDEPROTOKOLL,
}

# NOTE: PARDOK has no typ for corrections of a published Gesetz, only the Erläuterung tells them apart, e.g. 'Druckfehlerberichtigung'.
_BERICHTIGUNG_PATTERN = re.compile(r"\b(?:Druckfehler)?berichtigung\b", flags=re.IGNORECASE)

_DRS_DOKTYP: dict[str, Doktyp] = {
    DokTyp.Beschlussempfehlung: Doktyp.BESCHLUSSEMPF,
    DokTyp.Aenderungsantrag: Doktyp.ANTRAG,
    DokTyp.Antrag: Doktyp.ANTRAG,
}

_PROTOKOLL_LABELS = {
    ProtokollTyp.Beschluss: "Ausschuss Beschlussprotokoll",
    ProtokollTyp.Inhalt: "Ausschuss Inhaltsprotokoll",
    ProtokollTyp.Wort: "Ausschuss Wortprotokoll",
}

_DRS_LABELS: dict[str, str] = {
    DokTyp.Beschlussempfehlung: "Ausschuss Beschlussempfehlung",
    DokTyp.Aenderungsantrag: "Änderungsantrag",
}


def get_doktyp(position: Position, pdf: Pdf) -> Doktyp:
    """Return the kind of document in terms of the backend."""
    match position.art:
        case DokArt.Drs if position.is_entwurf:
            return Doktyp.ENTWURF

        case DokArt.Drs:
            return _DRS_DOKTYP.get(position.typ or "", Doktyp.SONSTIG)

        case DokArt.PlPr:
            return Doktyp.REDEPROTOKOLL

        case DokArt.APr:
            return _PROTOKOLL_DOKTYP[pdf.protokoll_typ] if pdf.protokoll_typ else Doktyp.SONSTIG

        case DokArt.GVBl if _BERICHTIGUNG_PATTERN.search(position.erlaeuterung or ""):
            return Doktyp.BERICHTIGUNG

        case DokArt.GVBl:
            return Doktyp.SONSTIG if position.typ == DokTyp.Bekanntmachung_GVBl else Doktyp.GESETZ


def get_titel(vorgang: GesetzVorgang, position: Position, pdf: Pdf) -> str:
    """Return the Titel of the Vorgang for a Gesetzentwurf, or else a description like ``Plenarprotokoll - 19/69``."""
    if position.is_entwurf:
        return vorgang.titel

    if position.art == DokArt.GVBl and position.drucksnr:
        return f"{position.art.label} Nr. {position.drucksnr}"

    label = position.art.label
    if position.art == DokArt.APr and pdf.protokoll_typ:
        label = _PROTOKOLL_LABELS[pdf.protokoll_typ]

    elif position.art == DokArt.Drs:
        label = _DRS_LABELS.get(position.typ or "", label)

    return f"{label} - {position.drucksnr}" if position.drucksnr else label


def get_ausschuss(position: Position) -> str | None:
    """Return the Ausschuss that debated (Ausschussprotokoll) or recommended (Beschlussempfehlung).

    PARDOK often lists the Hauptausschuss as Urheber of a Beschlussempfehlung although it is the one of a Fachausschuss, so its Erläuterung takes
    precedence, e.g. 'Beschlussempfehlung des Ausschusses für Kultur, Engagement und Demokratieförderung vom 31. August 2026'. The genitive is turned
    into the nominative, so the name matches the Urheber of the Ausschussprotokolle.
    """
    if position.typ == DokTyp.Beschlussempfehlung and (match := _BESCHLUSSEMPFEHLUNG_PATTERN.match(position.erlaeuterung or "")):
        name = _GENITIV_AUSSCHUSS_PATTERN.sub(r"\1", match["name"]).strip()
        if _is_ausschuss(name):
            return name

    return next((_FEDERFUEHREND_PATTERN.sub("", urheber).strip() for urheber in position.urheber if _is_ausschuss(urheber)), None)


def is_federfuehrend(position: Position) -> bool:
    """Whether the Ausschuss is the leading one."""
    return any(_FEDERFUEHREND_PATTERN.search(urheber) for urheber in position.urheber)


def get_autoren(position: Position) -> list[Autor]:
    """Return who wrote the document. Plenarprotokolle and the Gesetz- und Verordnungsblatt have no Autor."""
    if position.art in (DokArt.PlPr, DokArt.GVBl):
        return []

    if position.typ in VORLAGEN_DES_SENATS:
        return [Autor(organisation=LANDESREGIERUNG)]

    if position.art == DokArt.APr or position.typ == DokTyp.Beschlussempfehlung:
        ausschuss = get_ausschuss(position=position)
        return [Autor(organisation=ausschuss)] if ausschuss else []

    return [Autor(organisation=FRAKTIONEN.get(urheber, urheber)) for urheber in position.urheber]


def _get_hashes(cache: Cache) -> list[DokumentHash]:
    pdf_hashes = [(Mime.APPLICATIONPDF, hash_) for hash_ in hash_bytes(cache.get_bytes(Key.DOCUMENT))]
    hashes = [*pdf_hashes, (Mime.TEXTPLAIN, hash_text(cache.get_text(Key.TEXT)))]
    return [DokumentHash(mime=mime, strategy=HashStrategy(strategy), value=value) for mime, (value, strategy) in hashes]


def build_dokument(vorgang: GesetzVorgang, position: Position, pdf: Pdf, cache: Cache) -> Dokument | None:
    """Build a document. Returns None as long as the date, the PDF or its text is missing."""
    zp_referenz = position.datum or position.verkuendet
    if zp_referenz is None or Key.DOCUMENT not in cache or Key.TEXT not in cache:
        return None

    # NOTE: The cache can still contain summaries of Protokolle from the time when we created them.
    has_summary = not position.is_protokoll and Key.SUMMARY in cache

    return Dokument(
        typ=get_doktyp(position=position, pdf=pdf),
        titel=get_titel(vorgang=vorgang, position=position, pdf=pdf),
        kurztitel=cache.get_text(Key.SHORT_TITEL) if Key.SHORT_TITEL in cache else UNSET,
        volltext=cache.get_text(Key.TEXT),
        zp_referenz=zp_referenz,
        zp_modifiziert=cache.get_timestamp(Key.LAST_MODIFIED) if Key.LAST_MODIFIED in cache else zp_referenz,
        link=pdf.url,
        hash_=_get_hashes(cache=cache),
        autoren=get_autoren(position=position),
        drucksnr=position.drucksnr or UNSET,
        zusammenfassung=[Zusammenfassungstupel(inhalt=cache.get_text(Key.SUMMARY), typ="full-llm")] if has_summary else UNSET,
    )


def _is_ausschuss(name: str) -> bool:
    return "ausschuss" in name.lower()
