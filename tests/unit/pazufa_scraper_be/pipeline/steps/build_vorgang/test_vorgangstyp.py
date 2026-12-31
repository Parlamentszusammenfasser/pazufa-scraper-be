import pytest
from pazufa_corelib.api_client.models import Vorgangstyp

from pazufa_scraper_be.pipeline.steps.build_vorgang.vorgangstyp import get_vorgangstyp


@pytest.mark.parametrize(
    ("titel", "expected"),
    [
        ("Gesetz über die Weiterentwicklung der Bibliotheken", Vorgangstyp.GG_LAND_PARL),
        ("Haushaltsgesetz 2026/2027", Vorgangstyp.GG_LAND_PARL_HAUSHALT),
        ("Haushaltsbegleitgesetz zum Nachtragshaushaltsgesetz 2019 und zum Haushaltsgesetz 2020/2021", Vorgangstyp.GG_LAND_PARL_HAUSHALT),
        ("Viertes Gesetz zur Änderung (Viertes Nachtragshaushaltsgesetz 2024/2025)", Vorgangstyp.GG_LAND_PARL_NACHTRAGSHAUSHALT),
        ("Gesetz zum Staatsvertrag über den Rundfunk Berlin-Brandenburg", Vorgangstyp.GG_LAND_PARL_STAATSVERTRAG),
        ("Gesetz zu dem Ersten Staatsvertrag zur Änderung des Rundfunkstaatsvertrages", Vorgangstyp.GG_LAND_PARL_STAATSVERTRAG),
        ("Gesetz zum Vierten Medienänderungsstaatsvertrag", Vorgangstyp.GG_LAND_PARL_STAATSVERTRAG),
        ("Gesetz zum NOOTS-Staatsvertrag", Vorgangstyp.GG_LAND_PARL_STAATSVERTRAG),
        ("Zustimmungsgesetz zu einem Staatsvertrag über ein gemeinsames Zentrum", Vorgangstyp.GG_LAND_PARL_STAATSVERTRAG),
        ("Gesetz zu dem Beitritt des Landes Berlin zu dem Abkommen über die Akademie", Vorgangstyp.GG_LAND_PARL_STAATSVERTRAG),
        ("Gesetz zu dem Vertrag zwischen dem Heiligen Stuhl und dem Land Berlin", Vorgangstyp.GG_LAND_PARL_STAATSVERTRAG),
        ("Staatsvertrag über die Gründung der Klassenlotterie der Länder", Vorgangstyp.GG_LAND_PARL_STAATSVERTRAG),
        ("Gesetz zur Änderung des Ausführungsgesetzes zum Glücksspielstaatsvertrag", Vorgangstyp.GG_LAND_PARL),
        ("Gesetz zur Umsetzung des Staatsvertrages über die Hochschulzulassung", Vorgangstyp.GG_LAND_PARL),
        ("Erstes Gesetz zur Änderung des Gesetzes zum Vertrag mit der Evangelischen Kirche", Vorgangstyp.GG_LAND_PARL),
    ],
)
def test__get_vorgangstyp(titel: str, expected: Vorgangstyp) -> None:
    """Gesetze that only mention a Staatsvertrag or Nachtragshaushalt are not of that typ."""
    assert get_vorgangstyp(titel=titel) == expected
