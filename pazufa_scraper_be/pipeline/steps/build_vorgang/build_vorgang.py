import logging
import uuid
from typing import Self

from pazufa_corelib.api_client.models import Dokument, VgIdent, Vorgang
from pazufa_corelib.api_client.types import UNSET, Unset

from pazufa_scraper_be.cache import DokumentCaches
from pazufa_scraper_be.constants import SCRAPER_UUID
from pazufa_scraper_be.pardok import GesetzVorgang
from pazufa_scraper_be.pipeline.base import DropItemError, Item
from pazufa_scraper_be.pipeline.stats import DokumentCounter, Stats, VorgangCounter
from pazufa_scraper_be.pipeline.steps.build_vorgang.dokument import build_dokument, get_autoren
from pazufa_scraper_be.pipeline.steps.build_vorgang.rules import (
    StationDraft,
    apply_rules,
    complete_outcome,
    remove_preliminary_outcomes,
    split_joint_lesungen,
    turn_votes_into_lesungen,
)
from pazufa_scraper_be.pipeline.steps.build_vorgang.station import build_stationen, get_stationstyp_and_gremium
from pazufa_scraper_be.pipeline.steps.build_vorgang.vorgangstyp import get_vorgangstyp

logger = logging.getLogger(__name__)


class BuildVorgang:
    """Builds the Vorgang for the backend from the data of PARDOK and the cached documents."""

    def __init__(self: Self, caches: DokumentCaches, stats: Stats) -> None:
        """Initialize the step."""
        self._caches = caches
        self._stats = stats

    async def process(self: Self, item: Item) -> None:
        """Build the Vorgang."""
        source = item.source
        entwurf = source.entwurf
        if entwurf is None:
            raise DropItemError(reason="There is no Gesetzentwurf.", counter=VorgangCounter.DROP_INCORRECT)

        drafts = self._create_drafts(source=source)
        turn_votes_into_lesungen(drafts=drafts)
        result = apply_rules(drafts=drafts)
        for draft in result.held_back:
            self._stats.increment(DokumentCounter.HELD_BACK)
            msg = f"[{source.id} - {draft.position.id}]: '{draft.position.typ}' waits for the Position it belongs to."
            logger.info(msg)

        for draft in [draft for draft in result.drafts if get_stationstyp_and_gremium(draft=draft) is None]:
            result.drafts.remove(draft)
            self._stats.increment(DokumentCounter.LEFT_OUT)
            self._stats.add_notice(f"[{source.id}]: Left out {draft.position.typ or 'document'} {draft.position.drucksnr}, no Stationstyp fits.")

        drafts = split_joint_lesungen(drafts=result.drafts)
        remove_preliminary_outcomes(drafts=drafts)
        if missing_outcome := complete_outcome(drafts=drafts):
            self._stats.add_notice(f"[{source.id}]: {missing_outcome}")

        if not drafts:
            raise DropItemError(reason="Could not create any Station.", counter=VorgangCounter.DROP_NO_STATIONS)

        item.vorgang = Vorgang(
            api_id=uuid.uuid5(SCRAPER_UUID, source.id),
            titel=source.titel,
            kurztitel=_get_kurztitel(drafts=drafts),
            wahlperiode=source.wahlperiode,
            typ=get_vorgangstyp(titel=source.titel),
            initiatoren=get_autoren(position=entwurf),
            stationen=build_stationen(drafts=drafts),
            ids=_get_ids(source=source),
            links=[f"https://pardok.parlament-berlin.de/portala/vorgang/{source.id}"],
            schlagworte=list(source.schlagworte) or UNSET,
            # NOTE: Following should be revisited
            verfassungsaendernd=False,
        )
        logger.debug("[%s]: Built as %s with %d Stationen.", source.id, item.vorgang.typ.value, len(item.vorgang.stationen))

    def _create_drafts(self: Self, source: GesetzVorgang) -> list[StationDraft]:
        """Create a draft for every Position that has at least one usable document."""
        drafts = []
        for position in source.positionen:
            dokumente = [
                dokument
                for pdf in position.pdfs
                if (dokument := build_dokument(vorgang=source, position=position, pdf=pdf, cache=self._caches.get(art=position.art, pdf=pdf)))
            ]
            if dokumente:
                drafts.append(StationDraft(vorgang_id=source.id, position=position, dokumente=dokumente, beratungsstand=position.beratungsstand))

            else:
                logger.debug("[%s - %s]: Left out '%s', its date, PDF or text is missing.", source.id, position.id, position.typ)

        return drafts


def _get_ids(source: GesetzVorgang) -> list[VgIdent]:
    ids = [VgIdent(id=source.id, typ="vorgnr")]
    if source.entwurf and source.entwurf.drucksnr:
        ids.append(VgIdent(id=source.entwurf.drucksnr, typ="initdrucks"))

    return ids


def _get_kurztitel(drafts: list[StationDraft]) -> str | Unset | None:
    dokumente: list[Dokument] = [dokument for draft in drafts for dokument in draft.dokumente]
    return next((dokument.kurztitel for dokument in dokumente if dokument.kurztitel), UNSET)
