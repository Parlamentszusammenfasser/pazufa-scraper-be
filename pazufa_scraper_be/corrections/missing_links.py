"""Shared by the Wahlperioden without links to the Plenarprotokolle, although the PDFs are available at the usual address."""

from pazufa_scraper_be.corrections.base import AdaptPositionen
from pazufa_scraper_be.pardok import DokArt, Pdf, Position, ProtokollTyp

_BASE_URL = "https://pardok.parlament-berlin.de/starweb/adis/citat/VT"

# NOTE: E.g. p11-037.pdf, but p12083.pdf.
_WAHLPERIODE_WITH_HYPHEN = 11


def link_plenarprotokoll(position: Position) -> Position:
    """Return the Position with a link to its Plenarprotokoll, or the same one if it already has one or no number."""
    if position.art != DokArt.PlPr or position.pdfs or not (position.nummer or "").isdecimal():
        return position

    wahlperiode = position.wahlperiode
    separator = "-" if wahlperiode == _WAHLPERIODE_WITH_HYPHEN else ""
    url = f"{_BASE_URL}/{wahlperiode}/PlenarPr/p{wahlperiode}{separator}{int(position.nummer or 0):03d}.pdf"
    return position.model_copy(update={"pdfs": (Pdf(url=url, protokoll_typ=ProtokollTyp.Wort),)})


LINK_PLENARPROTOKOLLE = AdaptPositionen(
    reason="D21: PARDOK does not link the Plenarprotokolle, but they are available at the usual address.",
    adapt=link_plenarprotokoll,
)
