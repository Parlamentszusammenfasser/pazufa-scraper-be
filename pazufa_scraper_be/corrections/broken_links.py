r"""Shared by the Wahlperioden with broken links.

- Parts of the path are repeated or contain backslashes, e.g. ``.../citat/\VT\11\DruckSachen\...``.
- Ausschussprotokolle have another name than in the link, e.g. ``ha13-066-bp.pdf`` instead of ``ha13066.b.pdf``.
- Ausschüsse have another abbreviation than in the link, e.g. ``iso`` instead of ``inn``.
- Gesetzblätter are numbered with a hyphen instead of an underscore, e.g. ``g05420734-1.pdf``.
"""

import re

from pazufa_scraper_be.corrections.base import AdaptPositionen
from pazufa_scraper_be.pardok import DokArt, Pdf, Position

_BASE_URL = "https://pardok.parlament-berlin.de/starweb/adis/citat"
_PROTOKOLL_NAME_PATTERN = re.compile(r"/([a-z]+)(\d{2})-?(\d{3})[.-]([biw])p?(?:-auszug[\d-]*)?\.pdf$")
_NUMBERED_GVBL_PATTERN = re.compile(r"/(g\d+)_(\d+)\.pdf$")

# NOTE: Not a single PDF is available with the wrong ones.
_WRONG_ABBREVIATIONS = {
    "/ainnsicho11": "/innsicho11",
    "/arbetr11": "/arbbetr11",
    "/wirtsch/wi11": "/wi/wi11",
    "/d/d12": "/uad/uad12",
    "/uast/uast12": "/uastellenplan/uastellenplan12",
    "/bund/bund13": "/bebbm/bebbm13",
    "/inn/inn13": "/iso/iso13",
    "/verf/verf13": "/vfs/vfs13",
}


def repair_links(position: Position) -> Position:
    """Return the Position with working links, or the same one if there is nothing to repair."""
    pdfs = tuple(_repair(pdf=pdf) for pdf in position.pdfs)
    return position if pdfs == position.pdfs else position.model_copy(update={"pdfs": pdfs})


def _repair(pdf: Pdf) -> Pdf:
    # NOTE: Everything up to the Wahlperiode is the same for all PDFs.
    _, separator, path = re.sub(r"%5C|\\", "/", pdf.url, flags=re.IGNORECASE).rpartition("/VT/")
    return pdf.model_copy(update={"url": f"{_BASE_URL}/VT/{path}"}) if separator else pdf


REPAIR_LINKS = AdaptPositionen(
    reason="D9: Some links do not work because of a broken path. The PDFs are available at the usual location.",
    adapt=repair_links,
)


def repair_protokoll_names(position: Position) -> Position:
    """Return the Position with working links to Ausschussprotokolle, or the same one if there is nothing to repair."""
    if position.art != DokArt.APr:
        return position

    # NOTE: Some Protokolle are linked with both names, so we only keep one of them, preferably the one with a Protokolltyp.
    by_url: dict[str, Pdf] = {}
    for pdf in position.pdfs:
        url = _PROTOKOLL_NAME_PATTERN.sub(repl=r"/\1\2-\3-\4p.pdf", string=pdf.url)
        for wrong, right in _WRONG_ABBREVIATIONS.items():
            url = url.replace(wrong, right)

        if url not in by_url or by_url[url].protokoll_typ is None:
            by_url[url] = pdf.model_copy(update={"url": url})

    pdfs = tuple(by_url.values())
    return position if pdfs == position.pdfs else position.model_copy(update={"pdfs": pdfs})


# NOTE: Not for WP 14, where the PDFs do have the short names.
REPAIR_PROTOKOLL_NAMES = AdaptPositionen(
    reason="D17: The PDFs of many Ausschussprotokolle are available under another name.",
    adapt=repair_protokoll_names,
)


def repair_gvbl_names(position: Position) -> Position:
    """Return the Position with working links to Gesetzblätter, or the same one if there is nothing to repair."""
    if position.art != DokArt.GVBl:
        return position

    pdfs = tuple(pdf.model_copy(update={"url": _NUMBERED_GVBL_PATTERN.sub(repl=r"/\1-\2.pdf", string=pdf.url)}) for pdf in position.pdfs)
    return position if pdfs == position.pdfs else position.model_copy(update={"pdfs": pdfs})


REPAIR_GVBL_NAMES = AdaptPositionen(
    reason="D13: The PDFs of some Gesetzblätter are available with a hyphen instead of an underscore in their name.",
    adapt=repair_gvbl_names,
)
