"""Corrections for WP 12. The numbers refer to docs/pardok-feedback.md."""

from collections.abc import Sequence

from pazufa_scraper_be.corrections.ausschuss_names import FULL_AUSSCHUSS_NAMES
from pazufa_scraper_be.corrections.base import Correction, DropPosition, ReplaceValue
from pazufa_scraper_be.corrections.broken_links import REPAIR_PROTOKOLL_NAMES
from pazufa_scraper_be.corrections.missing_links import LINK_PLENARPROTOKOLLE
from pazufa_scraper_be.corrections.outcome_from_remark import OUTCOME_FROM_REMARK
from pazufa_scraper_be.pardok import DokTyp

CORRECTIONS: Sequence[Correction] = (
    OUTCOME_FROM_REMARK,
    FULL_AUSSCHUSS_NAMES,
    LINK_PLENARPROTOKOLLE,
    REPAIR_PROTOKOLL_NAMES,
    ReplaceValue(
        vorgang_id="B-263",
        position_id="D-48173",
        reason="D22: The Plenarprotokoll calls it 'I. und II. Lesung'. The backend rejects a decision after a single Lesung.",
        field="typ",
        wrong=DokTyp.Lesung_II,
        right=DokTyp.Lesung_I_und_II,
    ),
    DropPosition(
        vorgang_id="B-1899",
        position_id="D-48629",
        reason="The Plenum had already decided. The backend rejects this order.",
    ),
    DropPosition(
        vorgang_id="B-2122",
        position_id="D-49803",
        reason="The Plenum had already decided. The backend rejects this order.",
    ),
    DropPosition(
        vorgang_id="B-3110",
        position_id="D-54418",
        reason="The Plenum had already decided. The backend rejects this order.",
    ),
    DropPosition(
        vorgang_id="B-3110",
        position_id="D-54419",
        reason="The Plenum had already decided. The backend rejects this order.",
    ),
)
