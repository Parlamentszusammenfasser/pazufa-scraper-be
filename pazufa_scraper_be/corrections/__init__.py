"""Corrections of mistakes in the data of PARDOK, one module per Wahlperiode.

To add a Wahlperiode, create ``wp<number>.py`` with ``CORRECTIONS`` and register it below.
"""

from collections.abc import Sequence

from . import wp11, wp12, wp13, wp14, wp15, wp16, wp17, wp18, wp19
from .base import AdaptPositionen, CorrectedGesetze, Correction, DropPosition, DropVorgang, ReplaceValue, apply_corrections

CORRECTIONS: dict[int, Sequence[Correction]] = {
    11: wp11.CORRECTIONS,
    12: wp12.CORRECTIONS,
    13: wp13.CORRECTIONS,
    14: wp14.CORRECTIONS,
    15: wp15.CORRECTIONS,
    16: wp16.CORRECTIONS,
    17: wp17.CORRECTIONS,
    18: wp18.CORRECTIONS,
    19: wp19.CORRECTIONS,
}


def get_corrections(wahlperiode: int) -> Sequence[Correction]:
    """Return the corrections of a Wahlperiode. Most likely there are none for a new one."""
    return CORRECTIONS.get(wahlperiode, ())
