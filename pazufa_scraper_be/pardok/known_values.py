"""Values PARDOK used in WP 19 and at the beginning of WP 20.

Every other value is reported, because it could mean that PARDOK renamed something we rely on. Add it here if it is irrelevant for Gesetze, or
otherwise adapt the rest of the code first.
"""

DOKUMENTARTEN = frozenset({"A", "D", "G", "P", "X"})

VORGANGSTYPEN = frozenset(
    {
        "Aktuelle Stunde",
        "Antrag",
        "Antrag (Gesetzentwurf)",
        "Antrag (Wahlvorschlag)",
        "Ausschussbesprechung § 21 Abs. 3 GO",
        "Behandlung im Plenum",
        "Bekanntmachung (Gesetz- und Verordnungsblatt)",
        "Beschlüsse zum parlamentarischen Verfahren",
        "Erklärungen § 66 GO",
        "Erklärungen § 72 GO",
        "Mitteilung zur Kenntnisnahme",
        "Mitteilung zur Kenntnisnahme (Schlussbericht)",
        "Mitteilung zur Kenntnisnahme (Zwischenbericht)",
        "Mündliche Anfrage",
        "Nachrufe u. Gedenkreden",
        "Neufassung",
        "Ordnungsruf",
        "Persönliche Bemerkungen § 65 GO",
        "Regierungserklärung",
        "Schriftliche Anfrage",
        "Unterrichtung",
        "Verordnung",
        "Vorlage zur Beschlussfassung",
        "Vorlage zur Beschlussfassung (Gesetzentwurf)",
        "Vorlage zur Beschlussfassung gem. § 38 GO",
        "Vorlage zur Kenntnisnahme",
        "Wahlvorschlag",
    }
)

DOKUMENTTYPEN = frozenset(
    {
        "Aktuelle Stunde",
        "Antrag",
        "Antrag (Gesetzentwurf)",
        "Antrag (Wahlvorschlag)",
        "Antwort",
        "Ausschussberatung",
        "Ausschussbericht",
        "Ausschussbericht (Zwischenbericht)",
        "Ausschussbesprechung § 21 Abs. 3 GO",
        "Behandlung im Plenum",
        "Bekanntmachung (Gesetz- und Verordnungsblatt)",
        "Beschlussempfehlung",
        "Beschlussempfehlung und Ausschussbericht",
        "Beschlüsse zum parlamentarischen Verfahren",
        "Erklärungen § 66 GO",
        "Erklärungen § 72 GO",
        "Gesetz- und Verordnungsblatt",
        "I. Lesung",
        "II. Lesung",
        "Mitteilung zur Kenntnisnahme",
        "Mitteilung zur Kenntnisnahme (Schlussbericht)",
        "Mitteilung zur Kenntnisnahme (Zwischenbericht)",
        "Mündliche Anfrage",
        "Nachrufe u. Gedenkreden",
        "Neufassung",
        "Ordnungsruf",
        "Persönliche Bemerkungen § 65 GO",
        "Regierungserklärung",
        "Schriftliche Anfrage",
        "Unterrichtung",
        "Verordnung",
        "Vorlage zur Beschlussfassung",
        "Vorlage zur Beschlussfassung (Gesetzentwurf)",
        "Vorlage zur Beschlussfassung (Gesetzentwurf/Ergänzung)",
        "Vorlage zur Beschlussfassung gem. § 38 GO",
        "Vorlage zur Kenntnisnahme",
        "Wahlvorschlag",
        "Änderungsantrag",
    }
)
