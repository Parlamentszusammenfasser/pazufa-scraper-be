"""Corrections for WP 13. The numbers refer to docs/pardok-feedback.md."""

from collections.abc import Sequence

from pazufa_scraper_be.corrections.ausschuss_names import FULL_AUSSCHUSS_NAMES
from pazufa_scraper_be.corrections.base import Correction
from pazufa_scraper_be.corrections.broken_links import REPAIR_LINKS, REPAIR_PROTOKOLL_NAMES
from pazufa_scraper_be.corrections.missing_links import LINK_PLENARPROTOKOLLE
from pazufa_scraper_be.corrections.outcome_from_remark import OUTCOME_FROM_REMARK

CORRECTIONS: Sequence[Correction] = (OUTCOME_FROM_REMARK, FULL_AUSSCHUSS_NAMES, LINK_PLENARPROTOKOLLE, REPAIR_LINKS, REPAIR_PROTOKOLL_NAMES)
