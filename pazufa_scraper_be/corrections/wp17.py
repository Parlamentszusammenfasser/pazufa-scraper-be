"""Corrections for WP 17. The numbers refer to docs/pardok-feedback.md."""

from collections.abc import Sequence
from datetime import UTC, datetime

from pazufa_scraper_be.corrections.base import Correction, DropPosition, ReplaceValue
from pazufa_scraper_be.pardok.models import DokArt, Pdf, ProtokollTyp

_BASE_URL = "https://pardok.parlament-berlin.de/starweb/adis/citat/VT/17"

CORRECTIONS: Sequence[Correction] = (
    DropPosition(
        vorgang_id="V-252213",
        position_id="D-253092",
        reason="F4: No Beratung after the rejection by the Plenum, the Protokoll only notes that the Antrag is already settled.",
    ),
    ReplaceValue(
        vorgang_id="V-268840",
        position_id="D-269246",
        reason="D11: Wrong year, see the Protokoll.",
        field="datum",
        wrong=datetime(2014, 4, 6, tzinfo=UTC),
        right=datetime(2016, 4, 6, tzinfo=UTC),
    ),
    ReplaceValue(
        vorgang_id="V-240254",
        position_id="D-241379",
        reason="D14: Links the Protokoll of the 10. instead of the 12. Sitzung.",
        field="pdfs",
        wrong=(Pdf(url=f"{_BASE_URL}/AusschussPr/uph/uph17-010-bp.pdf", protokoll_typ=ProtokollTyp.Beschluss),),
        right=(Pdf(url=f"{_BASE_URL}/AusschussPr/uph/uph17-012-bp.pdf", protokoll_typ=ProtokollTyp.Beschluss),),
    ),
    ReplaceValue(
        vorgang_id="V-225450",
        position_id="D-227439",
        reason="D15: The 9. Sitzung of the Hauptausschuss is listed as 9. Sitzung of the Plenum.",
        field="art",
        wrong=DokArt.PlPr,
        right=DokArt.APr,
    ),
    ReplaceValue(
        vorgang_id="V-225450",
        position_id="D-227439",
        reason="D15: Links the Plenarprotokoll instead of the Protokolle of the Hauptausschuss.",
        field="pdfs",
        wrong=(Pdf(url=f"{_BASE_URL}/PlenarPr/p17-009-wp.pdf", protokoll_typ=ProtokollTyp.Wort),),
        right=(
            Pdf(url=f"{_BASE_URL}/AusschussPr/h/h17-009-bp.pdf", protokoll_typ=ProtokollTyp.Beschluss),
            Pdf(url=f"{_BASE_URL}/AusschussPr/h/h17-009-ip.pdf", protokoll_typ=ProtokollTyp.Inhalt),
        ),
    ),
    DropPosition(
        vorgang_id="V-225450",
        position_id="D-226943",
        reason="D16: The 6. Sitzung of the Hauptausschuss is listed twice, the date of this one is wrong.",
    ),
)
