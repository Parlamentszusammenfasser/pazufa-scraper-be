"""Corrections for WP 15. The numbers refer to docs/pardok-feedback.md."""

from collections.abc import Sequence
from datetime import UTC, datetime

from pazufa_scraper_be.corrections.base import Correction, DropPosition, ReplaceValue
from pazufa_scraper_be.corrections.broken_links import REPAIR_GVBL_NAMES
from pazufa_scraper_be.corrections.outcome_from_remark import OUTCOME_FROM_REMARK
from pazufa_scraper_be.pardok.models import Pdf

_BASE_URL = "https://pardok.parlament-berlin.de/starweb/adis/citat/VT/15"

CORRECTIONS: Sequence[Correction] = (
    OUTCOME_FROM_REMARK,
    REPAIR_GVBL_NAMES,
    DropPosition(
        vorgang_id="V-358",
        position_id="D-157493",
        reason="The Antrag was already withdrawn in the Plenum. The backend rejects this order.",
    ),
    DropPosition(
        vorgang_id="V-358",
        position_id="D-157494",
        reason="The Antrag was already withdrawn in the Plenum. The backend rejects this order.",
    ),
    DropPosition(
        vorgang_id="V-167497",
        position_id="D-168765",
        reason="Only refers the Vorgang to other Ausschüsse. The backend rejects so many debates in the Plenum.",
    ),
    DropPosition(
        vorgang_id="V-167497",
        position_id="D-169479",
        reason="Only refers the Vorgang to other Ausschüsse. The backend rejects so many debates in the Plenum.",
    ),
    DropPosition(
        vorgang_id="V-167497",
        position_id="D-172315",
        reason="Only corrects the list of votes of the previous Sitzung.",
    ),
    DropPosition(
        vorgang_id="V-786",
        position_id="D-150227",
        reason="Only refers the Vorgang to other Ausschüsse. The backend rejects so many debates in the Plenum.",
    ),
    DropPosition(
        vorgang_id="V-786",
        position_id="D-150229",
        reason="Only refers the Vorgang to other Ausschüsse. The backend rejects so many debates in the Plenum.",
    ),
    ReplaceValue(
        vorgang_id="V-1406",
        position_id="D-153359",
        reason="D11: Wrong day, see the Protokoll.",
        field="datum",
        wrong=datetime(2003, 12, 10, tzinfo=UTC),
        right=datetime(2003, 12, 8, tzinfo=UTC),
    ),
    ReplaceValue(
        vorgang_id="V-1229",
        position_id="D-152535",
        reason="D14: Links another Gesetz, the PDF of this one is not available.",
        field="pdfs",
        wrong=(Pdf(url=f"{_BASE_URL}/gvbl/g05220338.pdf", protokoll_typ=None),),
        right=(),
    ),
)
