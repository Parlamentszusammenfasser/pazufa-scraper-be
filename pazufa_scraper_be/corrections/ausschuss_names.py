"""Shared by the old Wahlperioden in which PARDOK abbreviates the names of some Ausschüsse, e.g. ``AVerf`` or ``UA Theater (AHaupt)``.

The names are the ones in the header of the Protokolle, written like PARDOK does it for all other Ausschüsse.
"""

import re

from pazufa_scraper_be.corrections.base import AdaptPositionen
from pazufa_scraper_be.pardok import Position

_NAMES = {
    "AGes": "Ausschuss für Gesundheit",
    "ASoz": "Ausschuss für Soziales",
    "AStadtUm": "Ausschuss für Stadtentwicklung und Umweltschutz",
    "AVerf": "Ausschuss für Verfassungsschutz",
    "AVuB": "Ausschuss für Verkehr und Betriebe",
    "AWiBetr": "Ausschuss für Wirtschaft und Betriebe",
    "AWiTech": "Ausschuss für Wirtschaft und Technologie",
    "UA DatenSch (AInnSichO)": "Unterausschuss Datenschutz [Ausschuss für Inneres, Sicherheit und Ordnung]",
    "UA Datenschutz (AInnSichO)": "Unterausschuss Datenschutz [Ausschuss für Inneres, Sicherheit und Ordnung]",
    "UA Gesundheit (AGesSozMi)": "Unterausschuss Gesundheit [Ausschuss für Gesundheit, Soziales und Migration]",
    "UA KHB (AHaupt)": "Unterausschuss Krankenhausbetriebe [Hauptausschuss]",
    "UA KIT (AHaupt)": "Unterausschuss Kommunikations- und Informationstechnik [Hauptausschuss]",
    "UA KomInfTech (AHaupt)": "Unterausschuss Kommunikations- und Informationstechnik [Hauptausschuss]",
    "UA Krankenhaus (AHaupt)": "Unterausschuss Krankenhausbetriebe [Hauptausschuss]",
    "UA Krankenhausbetriebe (AHaupt)": "Unterausschuss Krankenhausbetriebe [Hauptausschuss]",
    "UA Stellenplan (AHaupt)": "Unterausschuss Stellenplan [Hauptausschuss]",
    "UA Theater (AHaupt)": "Unterausschuss Theater [Hauptausschuss]",
    "UA VermB (AHaupt)": "Unterausschuss Vermögensverwaltung und Beteiligungen [Hauptausschuss]",
    "UA WBF (AHaupt)": "Unterausschuss Wohnungsbauförderung [Hauptausschuss]",
    "UA WohnBauFörd (AHaupt)": "Unterausschuss Wohnungsbauförderung [Hauptausschuss]",
}

# NOTE: An "f" at the end is short for "(federführend)", which marks the leading Ausschuss.
_PATTERN = re.compile(rf"(?P<name>{'|'.join(re.escape(name) for name in _NAMES)})(?P<suffix>\s+f)?")


def replace_abbreviations(position: Position) -> Position:
    """Return the Position with full names of the Ausschüsse, or the same one if there is nothing to replace."""
    urheber = tuple(_replace(name=name) for name in position.urheber)
    return position if urheber == tuple(position.urheber) else position.model_copy(update={"urheber": urheber})


def _replace(name: str) -> str:
    match = _PATTERN.fullmatch(name.strip())
    if match is None:
        return name

    return _NAMES[match["name"]] + (" (federführend)" if match["suffix"] else "")


FULL_AUSSCHUSS_NAMES = AdaptPositionen(
    reason="D19: The names of some Ausschüsse are abbreviated.",
    adapt=replace_abbreviations,
)
