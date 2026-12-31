import logging
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field

from pazufa_scraper_be.pardok import known_values
from pazufa_scraper_be.pardok.api import load_all
from pazufa_scraper_be.pardok.api_client import AuthenticatedClient
from pazufa_scraper_be.pardok.api_client.api.plenarprotokoll import get_plenarprotokoll_list
from pazufa_scraper_be.pardok.api_client.api.vorgang import get_vorgang_list
from pazufa_scraper_be.pardok.api_client.models import PlenarprotokollDocument, VorgangDocument
from pazufa_scraper_be.pardok.models import Beratungsstand, GesetzVorgang, get_texts, is_gesetzentwurf, is_lesung

logger = logging.getLogger(__name__)


@dataclass
class LoadedGesetze:
    """All Gesetze of a Wahlperiode.

    Attributes:
        vorgaenge: The Gesetze.
        invalid_ids: Ids of Gesetze that could not be understood.
        notices: Hints that PARDOK changed something we might have to react to.
    """

    vorgaenge: list[GesetzVorgang] = field(default_factory=list)
    invalid_ids: list[str] = field(default_factory=list)
    notices: list[str] = field(default_factory=list)


async def load_gesetze(client: AuthenticatedClient, wahlperiode: int) -> LoadedGesetze:
    """Load all Gesetze of a Wahlperiode including the outcomes of their Lesungen.

    We read all Vorgänge and select the Gesetze on our own. The API does not complain about unknown values of a filter but answers with an empty list,
    so we would not notice if PARDOK renames something. We also do not use ``f.aktualisiert.start``: the timestamp of a Vorgang does not change if one of
    its documents does, and there is no endpoint for the Gesetz- und Verordnungsblatt.
    """
    filters = {"f_wahlperiode": [str(wahlperiode)]}
    vorgaenge = await load_all(endpoint=get_vorgang_list.asyncio_detailed, document_type=VorgangDocument, client=client, **filters)

    # NOTE: The answers of the API do not contain the Beratungsstand, but it can be used as filter. Unknown values can not be detected here, that is why
    # the pipeline reports a missing outcome.
    beratungsstaende: defaultdict[str, frozenset[Beratungsstand]] = defaultdict(frozenset)
    for beratungsstand in Beratungsstand:
        for id_ in await load_all(
            endpoint=get_plenarprotokoll_list.asyncio_detailed,
            document_type=PlenarprotokollDocument,
            client=client,
            f_beratungsstand=[beratungsstand.value],
            **filters,
        ):
            beratungsstaende[id_] |= {beratungsstand}

    result = LoadedGesetze(notices=find_unknown_values(documents=vorgaenge))
    for id_, vorgang in vorgaenge.items():
        if not is_gesetz(document=vorgang):
            continue

        try:
            result.vorgaenge.append(GesetzVorgang.from_api(document=vorgang, beratungsstaende=beratungsstaende))

        except KeyError, IndexError, ValueError:
            msg = f"[{id_}]: Could not parse Vorgang."
            logger.exception(msg)
            result.invalid_ids.append(id_)

    logger.debug("%d of %d Vorgänge are Gesetze.", len(result.vorgaenge) + len(result.invalid_ids), len(vorgaenge))
    return result


def is_gesetz(document: VorgangDocument) -> bool:
    """Whether the Vorgang contains a Gesetzentwurf or a Lesung.

    The Vorgangstyp is not reliable, e.g. a Volksbegehren is an 'Unterrichtung'. Vorgänge that only consist of an announcement in the Gesetz- und
    Verordnungsblatt do not count, there is no process to track.
    """
    typen = [typ for unterlage in document.unterlagen or [] for typ in get_texts(unterlage.drucksachentyp)]
    return any(is_gesetzentwurf(typ=typ) or is_lesung(typ=typ) for typ in typen)


def find_unknown_values(documents: dict[str, VorgangDocument]) -> list[str]:
    """Describe all values PARDOK did not use before, each with an example."""
    examples: dict[tuple[str, str], str] = {}

    def _check(name: str, values: Iterable[str], known: frozenset[str], id_: str) -> None:
        for value in values:
            if value not in known:
                examples.setdefault((name, value), id_)

    for id_, document in documents.items():
        _check(name="Vorgangstyp", values=get_texts(document.vorgangstyp), known=known_values.VORGANGSTYPEN, id_=id_)
        for unterlage in document.unterlagen or []:
            _check(name="Dokumentart", values=get_texts(unterlage.dokumentart), known=known_values.DOKUMENTARTEN, id_=id_)
            _check(name="Dokumenttyp", values=get_texts(unterlage.drucksachentyp), known=known_values.DOKUMENTTYPEN, id_=id_)

    return [f"PARDOK uses an unknown {name}: '{value}', e.g. in {id_}." for (name, value), id_ in examples.items()]
