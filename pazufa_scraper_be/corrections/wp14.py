"""Corrections for WP 14. The numbers refer to docs/pardok-feedback.md."""

from collections.abc import Sequence

from pazufa_scraper_be.corrections.ausschuss_names import FULL_AUSSCHUSS_NAMES
from pazufa_scraper_be.corrections.base import Correction, DropPosition
from pazufa_scraper_be.corrections.missing_links import LINK_PLENARPROTOKOLLE
from pazufa_scraper_be.corrections.outcome_from_remark import OUTCOME_FROM_REMARK

CORRECTIONS: Sequence[Correction] = (
    OUTCOME_FROM_REMARK,
    FULL_AUSSCHUSS_NAMES,
    LINK_PLENARPROTOKOLLE,
    DropPosition(
        vorgang_id="E-570",
        position_id="D-89264",
        reason="The Plenum had already decided. The backend rejects this order.",
    ),
    DropPosition(
        vorgang_id="E-579",
        position_id="D-89319",
        reason="The Plenum had already decided. The backend rejects this order.",
    ),
)
