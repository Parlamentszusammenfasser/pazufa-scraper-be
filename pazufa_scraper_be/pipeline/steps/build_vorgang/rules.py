"""Rules that turn the list of Positionen into the list of Stationen.

PARDOK documents every step as a Position of its own. Some of them belong together, e.g. a Beschlussempfehlung is the result of an Ausschussberatung.

NOTE: Only add rules that hold for every Vorgang. Mistakes in the data of a single Vorgang belong into ``pazufa_scraper_be/corrections``.
"""

import logging
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime
from enum import Enum, auto
from typing import Self

from pazufa_corelib.api_client.models import Dokument
from pazufa_corelib.api_client.types import Unset

from pazufa_scraper_be.pardok import Beratungsstand, DokArt, DokTyp, Position
from pazufa_scraper_be.pardok.models import LESUNGEN, is_lesung
from pazufa_scraper_be.pipeline.steps.build_vorgang.dokument import get_ausschuss

logger = logging.getLogger(__name__)

VOTES = frozenset({Beratungsstand.Angenommen, Beratungsstand.Abgelehnt})
OUTCOMES = VOTES | {Beratungsstand.Zurueckgezogen}


@dataclass(eq=False)
class StationDraft:
    """A Position with its documents that becomes a Station, unless a rule drops it or merges it into another one."""

    vorgang_id: str
    position: Position
    dokumente: list[Dokument]
    beratungsstand: frozenset[Beratungsstand]

    def __str__(self: Self) -> str:
        """Return a description for the log."""
        return f"{self.position.id} ({self.position.typ or self.position.art.label}, {self.position.drucksnr})"

    @property
    def log_prefix(self: Self) -> str:
        """Ids of Vorgang and Position."""
        return f"[{self.vorgang_id} - {self.position.id}]"

    @property
    def ausschuss(self: Self) -> str | None:
        """Ausschuss of the Position."""
        return get_ausschuss(position=self.position)

    @property
    def dates(self: Self) -> list[datetime]:
        """Dates of all documents."""
        return [dokument.zp_referenz for dokument in self.dokumente if not isinstance(dokument.zp_referenz, Unset)]

    def absorb(self: Self, other: Self) -> None:
        """Take over the documents and the outcome of another draft."""
        links = {dokument.link for dokument in self.dokumente}
        self.dokumente += [dokument for dokument in other.dokumente if dokument.link not in links]
        self.beratungsstand |= other.beratungsstand


class Direction(Enum):
    """Where to look for the target of a merge. The closest one is used."""

    PREVIOUS = auto()
    NEXT = auto()


@dataclass(frozen=True)
class DropRule:
    """Drops matching drafts."""

    name: str
    when: Callable[[StationDraft], bool]


@dataclass(frozen=True)
class MergeRule:
    """Merges matching drafts into another one.

    Attributes:
        name: Description used for logging.
        when: Selects the drafts to merge.
        into: Whether the second argument is a target for the first one.
        direction: Where to look for the target.
        hold_back: Whether to leave out drafts without target. Useful if the target is yet to come: the backend never removes a Station, so submitting
            a temporary one would leave a duplicate behind.
        blocked_by: Whether something in between the first and the second argument, looked up in all drafts, prevents the merge.
    """

    name: str
    when: Callable[[StationDraft], bool]
    into: Callable[[StationDraft, StationDraft], bool]
    direction: Direction = Direction.PREVIOUS
    hold_back: bool = False
    blocked_by: Callable[[StationDraft, StationDraft, Sequence[StationDraft]], bool] | None = None


type Rule = DropRule | MergeRule


def _is(draft: StationDraft, art: DokArt, *typen: str) -> bool:
    return draft.position.art == art and (not typen or draft.position.typ in typen)


def is_plenarsitzung_between(draft: StationDraft, target: StationDraft, drafts: Sequence[StationDraft]) -> bool:
    """Whether the Plenum debated the Vorgang after the latest document of ``target`` and before the earliest one of ``draft``."""
    start = max(target.dates)
    end = min(draft.dates)
    return any(start < date < end for other in drafts if _is(other, DokArt.PlPr) for date in other.dates)


def is_ausschussberatung_between(draft: StationDraft, target: StationDraft, drafts: Sequence[StationDraft]) -> bool:
    """Whether an Ausschuss debated the Vorgang between two Lesungen, i.e. the Plenum referred it back.

    Does not apply to the I. Lesung: Ausschüsse can already debate the Vorgang if it is postponed.
    """
    if draft.position.typ == DokTyp.Lesung_I or target.position.datum is None or draft.position.datum is None:
        return False

    # NOTE: An absorbed Änderungsantrag is older than the Lesung, so the dates of the documents can not be used here.
    start, end = target.position.datum, draft.position.datum
    return any(start < date < end for other in drafts if _is(other, DokArt.APr) for date in other.dates)


RULES: Sequence[Rule] = (
    DropRule(
        name="Drop debates without outcome, e.g. if they were postponed or only changed the Ausschussüberweisung",
        when=lambda draft: _is(draft, DokArt.PlPr, DokTyp.Behandlung_im_Plenum) and not draft.beratungsstand & OUTCOMES,
    ),
    MergeRule(
        name="Merge Position into the one given by a correction",
        when=lambda draft: draft.position.belongs_to is not None,
        into=lambda draft, target: draft.position.belongs_to == target.position.id,
        direction=Direction.NEXT,
    ),
    MergeRule(
        name="Merge Änderungsantrag into next Lesung",
        when=lambda draft: _is(draft, DokArt.Drs, DokTyp.Aenderungsantrag),
        into=lambda _, target: _is(target, DokArt.PlPr, *LESUNGEN),
        direction=Direction.NEXT,
        hold_back=True,
    ),
    MergeRule(
        name="Merge Lesungen split into multiple into first of its kind",
        when=lambda draft: _is(draft, DokArt.PlPr, *LESUNGEN),
        into=lambda draft, target: target.position.art == DokArt.PlPr and draft.position.typ == target.position.typ,
        blocked_by=is_ausschussberatung_between,
    ),
    MergeRule(
        name="Merge Ausschussberatungen of the same Ausschuss between two Plenarsitzungen into first one",
        when=lambda draft: _is(draft, DokArt.APr),
        into=lambda draft, target: _is(target, DokArt.APr) and draft.ausschuss == target.ausschuss,
        blocked_by=is_plenarsitzung_between,
    ),
    MergeRule(
        name="Merge Beschlussempfehlung into previous Ausschussberatung of the same Ausschuss",
        when=lambda draft: _is(draft, DokArt.Drs, DokTyp.Beschlussempfehlung),
        into=lambda draft, target: _is(target, DokArt.APr) and draft.ausschuss is not None and draft.ausschuss == target.ausschuss,
    ),
    MergeRule(
        name="Merge all Gesetz- und Verordnungsblätter into first one",
        when=lambda draft: _is(draft, DokArt.GVBl),
        into=lambda _, target: _is(target, DokArt.GVBl),
    ),
    MergeRule(
        name="Merge Ergänzung into initial Gesetzentwurf",
        when=lambda draft: _is(draft, DokArt.Drs, DokTyp.Vorlage_Gesetzentwurf_Ergaenzung),
        into=lambda _, target: _is(target, DokArt.Drs, DokTyp.Vorlage_Gesetzentwurf),
    ),
)


@dataclass(frozen=True)
class RulesResult:
    """Drafts that become a Station and those that wait for their target."""

    drafts: list[StationDraft]
    held_back: list[StationDraft]


def apply_rules(drafts: Sequence[StationDraft], rules: Sequence[Rule] = RULES) -> RulesResult:
    """Apply the rules one after another. The given drafts can be changed by merges."""
    remaining = list(drafts)
    held_back: list[StationDraft] = []

    for rule in rules:
        for draft in [draft for draft in remaining if rule.when(draft)]:
            match rule:
                case DropRule():
                    remaining.remove(draft)
                    logger.debug("%s: Dropped '%s'. Rule: %s", draft.log_prefix, draft.position.typ, rule.name)

                case MergeRule():
                    target = _find_target(rule=rule, draft=draft, drafts=remaining)
                    if target is not None:
                        target.absorb(other=draft)
                        remaining.remove(draft)
                        logger.debug("%s: Merged '%s' into %s. Rule: %s", draft.log_prefix, draft.position.typ, target, rule.name)

                    elif rule.hold_back:
                        held_back.append(draft)
                        remaining.remove(draft)

    return RulesResult(drafts=remaining, held_back=held_back)


def turn_votes_into_lesungen(drafts: Sequence[StationDraft]) -> None:
    """Treat a "Behandlung im Plenum" as II. Lesung if the Plenum voted on the Gesetz, or as III. one if there was a II. Lesung before.

    PARDOK uses this typ if the debate was not announced as Lesung, e.g. because the vote took place without debate, and sometimes by mistake.
    """
    has_lesung_ii = False
    for draft in drafts:
        if _is(draft, DokArt.PlPr, DokTyp.Behandlung_im_Plenum) and draft.beratungsstand & VOTES:
            typ = DokTyp.Lesung_III if has_lesung_ii else DokTyp.Lesung_II
            logger.debug("%s: '%s' counts as '%s' because the Plenum voted.", draft.log_prefix, draft.position.typ, typ)
            draft.position = draft.position.model_copy(update={"typ": typ})

        has_lesung_ii = has_lesung_ii or _is(draft, DokArt.PlPr, DokTyp.Lesung_II, DokTyp.Lesung_I_und_II)


def split_joint_lesungen(drafts: Sequence[StationDraft]) -> list[StationDraft]:
    """Turn every "I. und II. Lesung" into two Lesungen, because the backend expects a Station for each of them.

    All documents and the outcome belong to the II. Lesung. The I. one has no documents: the backend recognizes a Station by its documents, so if both
    had the Plenarprotokoll, it could not tell them apart and would reject every update of the Vorgang.
    """
    result: list[StationDraft] = []
    for draft in drafts:
        if not _is(draft, DokArt.PlPr, DokTyp.Lesung_I_und_II):
            result.append(draft)
            continue

        lesung_i = StationDraft(
            vorgang_id=draft.vorgang_id,
            position=draft.position.model_copy(update={"typ": DokTyp.Lesung_I}),
            dokumente=[],
            beratungsstand=frozenset(),
        )
        draft.position = draft.position.model_copy(update={"typ": DokTyp.Lesung_II})
        result += [lesung_i, draft]
        logger.debug("%s: Split '%s' into two Lesungen.", draft.log_prefix, DokTyp.Lesung_I_und_II)

    return result


def remove_preliminary_outcomes(drafts: Sequence[StationDraft]) -> None:
    """Only keep the decision of the last Lesung, e.g. a Gesetz accepted in the II. Lesung can still change if there is a III. one.

    The backend rejects a Vorgang that continues after it was accepted or rejected.
    """
    lesungen = [index for index, draft in enumerate(drafts) if _is(draft, DokArt.PlPr, *LESUNGEN)]
    for draft in drafts[: lesungen[-1]] if lesungen else []:
        if preliminary := sorted(draft.beratungsstand & VOTES):
            logger.debug("%s: Ignored outcome %s of '%s', another Lesung follows.", draft.log_prefix, ", ".join(preliminary), draft.position.typ)

        draft.beratungsstand -= VOTES


def complete_outcome(drafts: Sequence[StationDraft]) -> str | None:
    """Check whether PARDOK knows the outcome of the last Lesung, and derive it from the Gesetz- und Verordnungsblatt if not.

    Nothing gets published there without being accepted, and the backend rejects a Vorgang with a publication but without acceptance.

    Returns:
        Description of what is missing. It can also mean that PARDOK introduced a new Beratungsstand, which the API does not tell us.
    """
    if any(draft.beratungsstand - {Beratungsstand.Vertagt} for draft in drafts):
        return None

    lesungen = [draft for draft in drafts if draft.position.art == DokArt.PlPr and is_lesung(typ=draft.position.typ)]
    if lesungen and any(_is(draft, DokArt.GVBl) for draft in drafts):
        lesungen[-1].beratungsstand |= {Beratungsstand.Angenommen}
        return f"No Beratungsstand for '{lesungen[-1].position.typ}'. Counts as 'Angenommen' because it was published in the Gesetz- und Verordnungsblatt."

    if lesungen and lesungen[-1].position.typ != DokTyp.Lesung_I:
        return f"No Beratungsstand for '{lesungen[-1].position.typ}' although the Protokoll is published."

    return None


def _find_target(rule: MergeRule, draft: StationDraft, drafts: list[StationDraft]) -> StationDraft | None:
    index = drafts.index(draft)
    candidates = drafts[index + 1 :] if rule.direction == Direction.NEXT else drafts[:index][::-1]
    for candidate in candidates:
        if not rule.into(draft, candidate):
            continue

        if rule.blocked_by is None or not rule.blocked_by(draft, candidate, drafts):
            return candidate

        logger.debug("%s: Not merged into %s, there is a debate in between. Rule: %s", draft.log_prefix, candidate, rule.name)

    return None
