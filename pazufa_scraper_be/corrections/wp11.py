"""Corrections for WP 11. The numbers refer to docs/pardok-feedback.md."""

from collections.abc import Sequence

from pazufa_scraper_be.corrections.ausschuss_names import FULL_AUSSCHUSS_NAMES
from pazufa_scraper_be.corrections.base import Correction, DropPosition
from pazufa_scraper_be.corrections.broken_links import REPAIR_LINKS, REPAIR_PROTOKOLL_NAMES
from pazufa_scraper_be.corrections.missing_links import LINK_PLENARPROTOKOLLE
from pazufa_scraper_be.corrections.outcome_from_remark import OUTCOME_FROM_REMARK

CORRECTIONS: Sequence[Correction] = (
    OUTCOME_FROM_REMARK,
    FULL_AUSSCHUSS_NAMES,
    LINK_PLENARPROTOKOLLE,
    REPAIR_LINKS,
    REPAIR_PROTOKOLL_NAMES,
    DropPosition(
        vorgang_id="A-654",
        position_id="D-36117",
        reason="The Plenum had already decided. The backend rejects this order.",
    ),
    DropPosition(
        vorgang_id="A-207",
        position_id="D-37132",
        reason="Took place while the Plenum debated the II. Lesung for two days. The backend rejects this order.",
    ),
    DropPosition(
        vorgang_id="A-207",
        position_id="D-37146",
        reason="The Plenum had already decided. The backend rejects this order.",
    ),
    DropPosition(
        vorgang_id="A-207",
        position_id="D-37147",
        reason="The Plenum had already decided. The backend rejects this order.",
    ),
    DropPosition(
        vorgang_id="A-207",
        position_id="D-37148",
        reason="The Plenum had already decided. The backend rejects this order.",
    ),
    DropPosition(
        vorgang_id="A-207",
        position_id="D-37149",
        reason="The Plenum had already decided. The backend rejects this order.",
    ),
    DropPosition(
        vorgang_id="A-714",
        position_id="D-36323",
        reason="Took place on the day of the decision, so it counts as after it. The backend rejects this order.",
    ),
)
