"""Corrections for WP 18. The numbers refer to docs/pardok-feedback.md."""

from collections.abc import Sequence
from datetime import UTC, datetime

from pazufa_scraper_be.corrections.base import Correction, DropPosition, DropVorgang, ReplaceValue
from pazufa_scraper_be.corrections.broken_links import REPAIR_LINKS
from pazufa_scraper_be.pardok.models import Pdf, ProtokollTyp

_BASE_URL = "https://pardok.parlament-berlin.de/starweb/adis/citat/VT/18"

CORRECTIONS: Sequence[Correction] = (
    REPAIR_LINKS,
    DropVorgang(vorgang_id="V-335210", reason="Changes the rules of procedure of the Abgeordnetenhaus. It had Lesungen, but is no Gesetz."),
    DropPosition(
        vorgang_id="V-289420",
        position_id="D-293011",
        reason="The Hauptausschuss only discussed how to interpret the Gesetz, after it was accepted. The backend rejects this order.",
    ),
    ReplaceValue(
        vorgang_id="V-295179",
        position_id="D-295624",
        reason="D11: Wrong year, see the Protokoll.",
        field="datum",
        wrong=datetime(2017, 6, 20, tzinfo=UTC),
        right=datetime(2018, 6, 20, tzinfo=UTC),
    ),
    ReplaceValue(
        vorgang_id="V-274943",
        position_id="D-274944",
        reason="D11: Later than its I. Lesung. The Drucksache only says 'November 2016', so we use the day of the I. Lesung.",
        field="datum",
        wrong=datetime(2016, 11, 26, tzinfo=UTC),
        right=datetime(2016, 11, 24, tzinfo=UTC),
    ),
    ReplaceValue(
        vorgang_id="V-312469",
        position_id="D-315545",
        reason="D14: Links the Inhaltsprotokoll of another Ausschuss.",
        field="pdfs",
        wrong=(
            Pdf(url=f"{_BASE_URL}/AusschussPr/bjf/bjf18-045-bp.pdf", protokoll_typ=ProtokollTyp.Beschluss),
            Pdf(url=f"{_BASE_URL}/AusschussPr/h/h18-053-ip.pdf", protokoll_typ=ProtokollTyp.Inhalt),
        ),
        right=(
            Pdf(url=f"{_BASE_URL}/AusschussPr/bjf/bjf18-045-bp.pdf", protokoll_typ=ProtokollTyp.Beschluss),
            Pdf(url=f"{_BASE_URL}/AusschussPr/bjf/bjf18-045-ip.pdf", protokoll_typ=ProtokollTyp.Inhalt),
        ),
    ),
)
