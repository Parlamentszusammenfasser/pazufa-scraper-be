"""Corrections for WP 19. The numbers refer to docs/pardok-feedback.md."""

from collections.abc import Sequence
from datetime import UTC, datetime

from pazufa_scraper_be.corrections.base import Correction, DropPosition, ReplaceValue
from pazufa_scraper_be.pardok import Beratungsstand, Pdf, ProtokollTyp

_PLENARPROTOKOLLE_URL = "https://pardok.parlament-berlin.de/starweb/adis/citat/VT/19/PlenarPr"

CORRECTIONS: Sequence[Correction] = (
    DropPosition(
        vorgang_id="V-435029",
        position_id="D-452616",
        reason="F4: The Beratung after the rejection by the Plenum did not take place, it was removed from the agenda. The backend rejects this order.",
    ),
    ReplaceValue(
        vorgang_id="V-377997",
        position_id="D-383540",
        reason="D1: Links the Plenarprotokoll 19/14 instead of 19/40.",
        field="pdfs",
        wrong=(Pdf(url=f"{_PLENARPROTOKOLLE_URL}/p19-014-wp.pdf", protokoll_typ=ProtokollTyp.Wort),),
        right=(Pdf(url=f"{_PLENARPROTOKOLLE_URL}/p19-040-wp.pdf", protokoll_typ=ProtokollTyp.Wort),),
    ),
    ReplaceValue(
        vorgang_id="V-384190",
        position_id="D-391403",
        reason="D2: The outcome is missing, according to the Plenarprotokoll 19/50 the Gesetz was accepted.",
        field="beratungsstand",
        wrong=frozenset(),
        right=frozenset({Beratungsstand.Angenommen}),
    ),
    ReplaceValue(
        vorgang_id="V-377997",
        position_id="D-381651",
        reason="D3: Wrong month, see the Protokoll.",
        field="datum",
        wrong=datetime(2023, 11, 18, tzinfo=UTC),
        right=datetime(2023, 10, 18, tzinfo=UTC),
    ),
    ReplaceValue(
        vorgang_id="V-386470",
        position_id="D-455514",
        reason="D4: Wrong month, see the Drucksache 19/3423.",
        field="datum",
        wrong=datetime(2026, 7, 29, tzinfo=UTC),
        right=datetime(2026, 6, 29, tzinfo=UTC),
    ),
    ReplaceValue(
        vorgang_id="V-442091",
        position_id="D-445477",
        reason="D5: Wrong month, see the Gesetz- und Verordnungsblatt 5/2026.",
        field="datum",
        wrong=datetime(2026, 3, 16, tzinfo=UTC),
        right=datetime(2026, 2, 16, tzinfo=UTC),
    ),
    ReplaceValue(
        vorgang_id="V-378230",
        position_id="D-421692",
        reason="D6: Typo in the name of the Ausschuss.",
        field="erlaeuterung",
        wrong="Beschlussempfehlung des Ausschusses für für Umwelt und Klimaschutz vom 14.11.2024",
        right="Beschlussempfehlung des Ausschusses für Umwelt- und Klimaschutz vom 14.11.2024",
    ),
    ReplaceValue(
        vorgang_id="V-417361",
        position_id="D-421640",
        reason="D6: Typo in the name of the Ausschuss.",
        field="erlaeuterung",
        wrong="Beschlussempfehlung des Ausschusses für Ausschusses für Stadtentwicklung, Bauen und Wohnen vom 11. November 2024",
        right="Beschlussempfehlung des Ausschusses für Stadtentwicklung, Bauen und Wohnen vom 11. November 2024",
    ),
    ReplaceValue(
        vorgang_id="V-368137",
        position_id="D-382585",
        reason="D6: Typo in the name of the Ausschuss.",
        field="erlaeuterung",
        wrong="Beschlussempfehlung des Ausschusses für Umwelt und Klimaschutz vom 09.11.2023",
        right="Beschlussempfehlung des Ausschusses für Umwelt- und Klimaschutz vom 09.11.2023",
    ),
    *(
        ReplaceValue(
            vorgang_id="V-443877",
            position_id=position_id,
            reason="Entschließungsantrag that was debated together with the Gesetz in the I. Lesung. There is no Stationstyp for it.",
            field="belongs_to",
            wrong=None,
            right="D-443879",
        )
        for position_id in ("D-444338", "D-444340", "D-444342", "D-444344")
    ),
    *(
        DropPosition(
            vorgang_id="V-443877",
            position_id=position_id,
            reason="Mitteilung zur Kenntnisnahme, a report of the Senat after the Gesetz was published.",
        )
        for position_id in ("D-448113", "D-454772", "D-455235")
    ),
)
