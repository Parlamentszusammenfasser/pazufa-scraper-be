"""Shared by all Wahlperioden up to 15: PARDOK has no Beratungsstand for them but states the outcome in the Erläuterung of the Position."""

import re

from pazufa_scraper_be.corrections.base import AdaptPositionen
from pazufa_scraper_be.pardok import Beratungsstand, DokArt, Position

# NOTE: Case-sensitive on purpose. The outcome is a single word, e.g. 'ÄndAntr Drs 15/3694-1 wurde abgelehnt; Annahme'.
_OUTCOMES = {
    Beratungsstand.Angenommen: re.compile(r"\bAnnahme\b"),
    Beratungsstand.Abgelehnt: re.compile(r"\bAbgelehnt\b"),
    Beratungsstand.Zurueckgezogen: re.compile(r"\bZurückgezogen\b"),
    Beratungsstand.Vertagt: re.compile(r"\bVertagt\b"),
}


def read_outcome_from_remark(position: Position) -> Position:
    """Return the Position with the outcome stated in its Erläuterung, or the same one if there is none."""
    if position.art != DokArt.PlPr or position.beratungsstand or not position.erlaeuterung:
        return position

    outcomes = frozenset(outcome for outcome, pattern in _OUTCOMES.items() if pattern.search(position.erlaeuterung))
    return position.model_copy(update={"beratungsstand": outcomes}) if outcomes else position


OUTCOME_FROM_REMARK = AdaptPositionen(
    reason="F5: There is no Beratungsstand up to WP 15, but the Erläuterung contains it.",
    adapt=read_outcome_from_remark,
)
