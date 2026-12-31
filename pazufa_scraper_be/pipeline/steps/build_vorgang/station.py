"""Build the Stationen for the backend from the drafts."""

import logging
from collections.abc import Sequence
from datetime import datetime

from pazufa_corelib.api_client.models import Dokument, Gremium, Parlament, Station, Stationstyp
from pazufa_corelib.api_client.types import UNSET, Unset

from pazufa_scraper_be.pardok import Beratungsstand, DokArt, DokTyp
from pazufa_scraper_be.pipeline.steps.build_vorgang.dokument import is_federfuehrend
from pazufa_scraper_be.pipeline.steps.build_vorgang.rules import StationDraft

logger = logging.getLogger(__name__)

_PLENUM = "Plenum"
_GESETZESBLATT = "Gesetzesblatt"

# NOTE: The order matters if several apply, e.g. because parts of a Gesetz were voted on separately.
_VOTE_OUTCOMES = (
    (Beratungsstand.Angenommen, Stationstyp.PARL_AKZEPTANZ),
    (Beratungsstand.Abgelehnt, Stationstyp.PARL_ABLEHNUNG),
    (Beratungsstand.Zurueckgezogen, Stationstyp.PARL_ZURUECKGZ),
)


def get_stationstyp_and_gremium(draft: StationDraft) -> tuple[Stationstyp, str] | None:
    """Return Stationstyp and name of the Gremium, or None if no Stationstyp fits.

    There is also ``sonstig``, but the backend rejects the entire Vorgang if a Station has this typ.

    Together with the documents, they identify a Station at the backend. So a Beschlussempfehlung without Ausschussberatung gets the same ones as the
    Ausschussberatung would. If its Protokoll is published later, the backend adds it to the existing Station.
    """
    position = draft.position
    match position.art:
        case DokArt.PlPr:
            return Stationstyp.PARL_VOLLVLSGN, _PLENUM

        case DokArt.APr:
            return Stationstyp.PARL_AUSSCHBER, draft.ausschuss or ""

        case DokArt.GVBl:
            return Stationstyp.POSTPARL_GSBLT, _GESETZESBLATT

        case DokArt.Drs if position.is_entwurf:
            return Stationstyp.PARL_INITIATIV, _PLENUM

        case DokArt.Drs if position.typ == DokTyp.Beschlussempfehlung and draft.ausschuss:
            return Stationstyp.PARL_AUSSCHBER, draft.ausschuss

        case _:
            return None


def build_stationen(drafts: Sequence[StationDraft]) -> list[Station]:
    """Build a Station per draft, plus one for the outcome of a vote. Drafts without fitting Stationstyp are left out.

    ``meta_tiebreaker`` preserves our order for Stationen of the same day.
    """
    stationen: list[Station] = []
    for draft in drafts:
        typ_and_gremium = get_stationstyp_and_gremium(draft=draft)
        if typ_and_gremium is None:
            continue

        typ, gremium_name = typ_and_gremium
        zp_start, zp_modifiziert = _get_zeitpunkte(draft=draft)
        station = Station(
            typ=typ,
            titel=draft.position.typ or UNSET,
            gremium=Gremium(parlament=Parlament.BE, wahlperiode=draft.position.wahlperiode, name=gremium_name),
            gremium_federf=is_federfuehrend(position=draft.position) if draft.position.art == DokArt.APr else UNSET,
            zp_start=zp_start,
            zp_modifiziert=zp_modifiziert,
            dokumente=[*draft.dokumente],
            meta_tiebreaker=len(stationen),
        )
        outcome = _build_vote_outcome(station=station, draft=draft)

        # NOTE: The backend has no Stationstyp for other debates than Lesungen, and withdrawing a Gesetz does not require one.
        is_only_withdrawn = draft.position.typ == DokTyp.Behandlung_im_Plenum and outcome is not None and outcome.typ == Stationstyp.PARL_ZURUECKGZ
        if not is_only_withdrawn:
            stationen.append(station)
            logger.debug(
                "%s: Station %d is %s (%s) from '%s' with %d documents.",
                draft.log_prefix,
                len(stationen),
                typ.value,
                gremium_name,
                draft.position.typ,
                len(draft.dokumente),
            )

        if outcome is not None:
            outcome.meta_tiebreaker = len(stationen)
            stationen.append(outcome)
            logger.debug("%s: Station %d is %s, the outcome of '%s'.", draft.log_prefix, len(stationen), outcome.typ.value, draft.position.typ)

    return stationen


def _build_vote_outcome(station: Station, draft: StationDraft) -> Station | None:
    """Build the Station for the outcome of a vote. It has no documents, because the vote is part of the Plenarprotokoll, which belongs to the Lesung.

    The backend recognizes a Station without documents by its typ and Gremium. This is unambiguous because only the last Lesung has an outcome.
    """
    if station.typ != Stationstyp.PARL_VOLLVLSGN:
        return None

    for beratungsstand, typ in _VOTE_OUTCOMES:
        if beratungsstand in draft.beratungsstand:
            return Station(
                typ=typ,
                titel=beratungsstand.value,
                gremium=station.gremium,
                zp_start=station.zp_start,
                zp_modifiziert=station.zp_modifiziert,
                dokumente=[],
            )

    return None


def _get_zeitpunkte(draft: StationDraft) -> tuple[datetime | Unset, datetime | Unset]:
    zp_start = draft.position.verkuendet or draft.position.datum or UNSET
    zp_modifiziert = _get_last_modification(dokumente=draft.dokumente)

    # NOTE: This happens if a file was uploaded before the official date, the backend would reject it.
    if isinstance(zp_start, Unset) or isinstance(zp_modifiziert, Unset) or zp_modifiziert < zp_start:
        return zp_start, UNSET

    return zp_start, zp_modifiziert


def _get_last_modification(dokumente: Sequence[Dokument]) -> datetime | Unset:
    return max((dokument.zp_modifiziert for dokument in dokumente if not isinstance(dokument.zp_modifiziert, Unset)), default=UNSET)
