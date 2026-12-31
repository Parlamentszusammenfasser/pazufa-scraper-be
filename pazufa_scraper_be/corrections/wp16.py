"""Corrections for WP 16. The numbers refer to docs/pardok-feedback.md."""

from collections.abc import Sequence
from datetime import UTC, datetime

from pazufa_scraper_be.corrections.base import Correction, DropPosition, ReplaceValue
from pazufa_scraper_be.pardok.models import Pdf, ProtokollTyp

_BASE_URL = "https://pardok.parlament-berlin.de/starweb/adis/citat/VT/16"

CORRECTIONS: Sequence[Correction] = (
    DropPosition(
        vorgang_id="V-191045",
        position_id="D-193121",
        reason="Only refers the Vorgang to other Ausschüsse. The backend rejects so many debates in the Plenum.",
    ),
    DropPosition(
        vorgang_id="V-204889",
        position_id="D-223716",
        reason="D12: The Gesetzentwurf 16/2600 is listed twice, this one is the first volume of the Haushaltsplan.",
    ),
    ReplaceValue(
        vorgang_id="V-185527",
        position_id="D-185529",
        reason="D11: Wrong day, see the Plenarprotokoll.",
        field="datum",
        wrong=datetime(2007, 9, 17, tzinfo=UTC),
        right=datetime(2007, 9, 13, tzinfo=UTC),
    ),
    ReplaceValue(
        vorgang_id="V-184149",
        position_id="D-184441",
        reason="D14: It was the 15. Sitzung, see its Protokoll.",
        field="nummer",
        wrong="12",
        right="15",
    ),
    ReplaceValue(
        vorgang_id="V-184149",
        position_id="D-184441",
        reason="D14: Links the Protokolle of the 12. instead of the 15. Sitzung.",
        field="pdfs",
        wrong=(
            Pdf(url=f"{_BASE_URL}/AusschussPr/r/r16-012-bp.pdf", protokoll_typ=ProtokollTyp.Beschluss),
            Pdf(url=f"{_BASE_URL}/AusschussPr/r/r16-012-ip.pdf", protokoll_typ=ProtokollTyp.Inhalt),
        ),
        right=(
            Pdf(url=f"{_BASE_URL}/AusschussPr/r/r16-015-bp.pdf", protokoll_typ=ProtokollTyp.Beschluss),
            Pdf(url=f"{_BASE_URL}/AusschussPr/r/r16-015-wp.pdf", protokoll_typ=ProtokollTyp.Wort),
        ),
    ),
    ReplaceValue(
        vorgang_id="V-181508",
        position_id="D-181739",
        reason="D14: It was the 15. Sitzung, see its Protokoll.",
        field="nummer",
        wrong="12",
        right="15",
    ),
    ReplaceValue(
        vorgang_id="V-181508",
        position_id="D-181739",
        reason="D14: Links the Protokolle of the 12. instead of the 15. Sitzung.",
        field="pdfs",
        wrong=(
            Pdf(url=f"{_BASE_URL}/AusschussPr/r/r16-012-bp.pdf", protokoll_typ=ProtokollTyp.Beschluss),
            Pdf(url=f"{_BASE_URL}/AusschussPr/r/r16-012-ip.pdf", protokoll_typ=ProtokollTyp.Inhalt),
        ),
        right=(
            Pdf(url=f"{_BASE_URL}/AusschussPr/r/r16-015-bp.pdf", protokoll_typ=ProtokollTyp.Beschluss),
            Pdf(url=f"{_BASE_URL}/AusschussPr/r/r16-015-wp.pdf", protokoll_typ=ProtokollTyp.Wort),
        ),
    ),
)
