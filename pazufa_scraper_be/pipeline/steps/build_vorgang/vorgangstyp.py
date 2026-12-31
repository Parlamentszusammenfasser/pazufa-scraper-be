"""Decides on the typ of a Vorgang by its Titel, because PARDOK does not tell the different kinds of Gesetze apart."""

import re

from pazufa_corelib.api_client.models import Vorgangstyp

# E.g. 'Zweites Nachtragshaushaltsgesetz 2009', but not the 'Haushaltsbegleitgesetz zum Nachtragshaushaltsgesetz 2019'.
_NACHTRAGSHAUSHALT_PATTERN = re.compile(r"^(?!Haushaltsbegleitgesetz).*Nachtragshaushaltsgesetz", flags=re.IGNORECASE)
_HAUSHALT_PATTERN = re.compile(r"Haushaltsgesetz", flags=re.IGNORECASE)

# Only Gesetze that approve a Staatsvertrag, e.g. 'Gesetz zu dem Ersten Staatsvertrag zur Änderung ...' or 'Gesetz zum Abkommen über ...'. Those that
# implement one or change such a Gesetz are ordinary, e.g. 'Gesetz zur Änderung des Ausführungsgesetzes zum Glücksspielstaatsvertrag'.
_STAATSVERTRAG_PATTERN = re.compile(
    r"""^(?:Entwurf\ eines\ )?
    (?:
        (?:Zustimmungs)?gesetz(?:es)?\ (?:zum|zu\ dem|zu\ einem|über\ den|zur\ Neufassung\ des)\ (?:Beitritt\ des\ Landes\ Berlin\ (?:zum|zu\ dem)\ )?
        ["„]?(?:\w+ten\ )?(?:[\w-]*(?:staatsvertrag|abkommen)|Vertrag)
        |Staatsvertrag
    )""",
    flags=re.IGNORECASE | re.VERBOSE,
)


def get_vorgangstyp(titel: str) -> Vorgangstyp:
    """Return the typ of the Vorgang with this Titel."""
    if _NACHTRAGSHAUSHALT_PATTERN.search(titel):
        return Vorgangstyp.GG_LAND_PARL_NACHTRAGSHAUSHALT

    if _HAUSHALT_PATTERN.search(titel):
        return Vorgangstyp.GG_LAND_PARL_HAUSHALT

    if _STAATSVERTRAG_PATTERN.search(titel):
        return Vorgangstyp.GG_LAND_PARL_STAATSVERTRAG

    return Vorgangstyp.GG_LAND_PARL
