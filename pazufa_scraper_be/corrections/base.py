"""Kinds of corrections and how they are applied.

They change the data before anything else looks at it. So the rest of the package does not know about them, and as they are part of the fingerprint, a
new correction only leads to processing the affected Vorgang again.
"""

import logging
from collections import defaultdict
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from typing import Any, Self

from pazufa_scraper_be.pardok import GesetzVorgang, Position

logger = logging.getLogger(__name__)


@dataclass(frozen=True, kw_only=True)
class AdaptPositionen:
    """Adapts all Positionen, because PARDOK documents something differently in this Wahlperiode. It is no mistake of a single Vorgang.

    Attributes:
        reason: Why this is necessary, ideally with the number in docs/pardok-feedback.md.
        adapt: Returns the adapted Position, or the same one if there is nothing to do.
    """

    reason: str
    adapt: Callable[[Position], Position]


@dataclass(frozen=True, kw_only=True)
class DropVorgang:
    """Leaves out a Vorgang that is not a Gesetz.

    Attributes:
        vorgang_id: Vorgang to leave out.
        reason: Why this is necessary.
    """

    vorgang_id: str
    reason: str


@dataclass(frozen=True, kw_only=True)
class DropPosition:
    """Leaves out a Position.

    Attributes:
        vorgang_id: Vorgang the Position belongs to.
        position_id: Position to leave out.
        reason: Why this is necessary, ideally with the number in docs/pardok-feedback.md.
    """

    vorgang_id: str
    position_id: str
    reason: str


@dataclass(frozen=True, kw_only=True)
class ReplaceValue:
    """Replaces a single value of a Position.

    Attributes:
        vorgang_id: Vorgang the Position belongs to.
        position_id: Position to correct.
        reason: Why this is necessary, ideally with the number in docs/pardok-feedback.md.
        field: Name of the field of ``Position``.
        wrong: Value delivered by PARDOK. If it is a different one, PARDOK changed it, and the correction is not applied.
        right: Correct value.
    """

    vorgang_id: str
    position_id: str
    reason: str
    field: str
    wrong: Any
    right: Any

    def __post_init__(self: Self) -> None:
        """Validate the field, a typo would otherwise be ignored silently."""
        if self.field not in Position.model_fields:
            msg = f"[{self.vorgang_id} - {self.position_id}]: Position has no field '{self.field}'."
            raise ValueError(msg)


type _SingleCorrection = DropVorgang | DropPosition | ReplaceValue
type Correction = AdaptPositionen | _SingleCorrection


@dataclass(frozen=True)
class CorrectedGesetze:
    """All Gesetze, the ids of those that were corrected, and hints at corrections that are not needed anymore."""

    vorgaenge: list[GesetzVorgang]
    corrected_ids: list[str]
    notices: list[str]


def apply_corrections(vorgaenge: Iterable[GesetzVorgang], corrections: Sequence[Correction]) -> CorrectedGesetze:
    """Apply the corrections, first those for the entire Wahlperiode. The given Vorgänge are not changed."""
    adaptations = [correction for correction in corrections if isinstance(correction, AdaptPositionen)]
    pending: defaultdict[str, list[_SingleCorrection]] = defaultdict(list)
    for correction in corrections:
        if not isinstance(correction, AdaptPositionen):
            pending[correction.vorgang_id].append(correction)

    result = CorrectedGesetze(vorgaenge=[], corrected_ids=[], notices=[])
    for vorgang in vorgaenge:
        corrected: GesetzVorgang | None = vorgang
        for adaptation in adaptations:
            corrected = _adapt(vorgang=corrected, adaptation=adaptation)

        for correction in pending.pop(vorgang.id, []):
            if corrected is not None:
                corrected = _apply(vorgang=corrected, correction=correction, notices=result.notices)

        if corrected is not None:
            result.vorgaenge.append(corrected)

        if corrected is not vorgang:
            result.corrected_ids.append(vorgang.id)

    result.notices.extend(_describe_obsolete(correction=correction, why="PARDOK does not list the Vorgang") for left in pending.values() for correction in left)
    return result


def _adapt(vorgang: GesetzVorgang, adaptation: AdaptPositionen) -> GesetzVorgang:
    positionen = tuple(adaptation.adapt(position) for position in vorgang.positionen)
    if all(new is old for new, old in zip(positionen, vorgang.positionen, strict=True)):
        return vorgang

    changed_ids = [new.id for new, old in zip(positionen, vorgang.positionen, strict=True) if new is not old]
    logger.debug("[%s]: Adapted %s. %s", vorgang.id, ", ".join(changed_ids), adaptation.reason)
    return _with_positionen(vorgang=vorgang, positionen=positionen)


def _apply(vorgang: GesetzVorgang, correction: _SingleCorrection, notices: list[str]) -> GesetzVorgang | None:
    """Return the corrected Vorgang, the same one if the correction does not fit anymore, or None if it has to be left out."""
    if isinstance(correction, DropVorgang):
        msg = f"[{correction.vorgang_id}]: Left out. {correction.reason}"
        logger.info(msg)
        return None

    position = next((position for position in vorgang.positionen if position.id == correction.position_id), None)
    if position is None:
        notices.append(_describe_obsolete(correction=correction, why="PARDOK does not list the Position"))
        return vorgang

    others = [other for other in vorgang.positionen if other is not position]
    match correction:
        case DropPosition():
            positionen = others

        case ReplaceValue(field=field, wrong=wrong, right=right):
            if getattr(position, field) != wrong:
                notices.append(_describe_obsolete(correction=correction, why=f"PARDOK changed '{field}'"))
                return vorgang

            logger.debug("[%s - %s]: Replacing %s %r by %r.", vorgang.id, position.id, field, wrong, right)
            positionen = [*others, position.model_copy(update={field: right})]

    msg = f"[{correction.vorgang_id} - {correction.position_id}]: Corrected. {correction.reason}"
    logger.info(msg)

    return _with_positionen(vorgang=vorgang, positionen=positionen)


def _with_positionen(vorgang: GesetzVorgang, positionen: Iterable[Position]) -> GesetzVorgang:
    # NOTE: A different date can change the order.
    return vorgang.model_copy(update={"positionen": tuple(sorted(positionen, key=lambda position: position.sort_key))})


def _describe_obsolete(correction: _SingleCorrection, why: str) -> str:
    name = correction.vorgang_id if isinstance(correction, DropVorgang) else f"{correction.vorgang_id} - {correction.position_id}"
    return f"[{name}]: Correction was not applied, check whether it can be removed. {why}."
