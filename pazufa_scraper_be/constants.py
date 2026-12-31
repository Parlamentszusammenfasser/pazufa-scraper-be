import uuid

# Namespace of all ids we generate, and our identity at the backend. Changing it would duplicate everything.
SCRAPER_UUID = uuid.UUID("05dc56fc-24e1-442b-9f97-91d596d50471")

DOCUMENT_CHECK_MODIFIED_EVERY_DAYS = 7
DOCUMENT_NOT_FOUND_AFTER_DAYS = 28
SUBMISSION_ERROR_GRACE_PERIOD_DAYS = 30

LANDESREGIERUNG = "Landesregierung"

# The API delivers the short names of the Fraktionen. We submit the official ones, so there is a single Autor per Fraktion at the backend.
FRAKTIONEN = {
    "AfD": "Alternative für Deutschland (AfD)",
    "CDU": "Christlich Demokratische Union Deutschlands (CDU)",
    "Die Linke": "Die Linke Fraktion Berlin (Die Linke)",
    "FDP": "Freie Demokratische Partei (FDP)",
    "Grüne": "Bündnis 90/Die GRÜNEN (Grüne)",
    "SPD": "Sozialdemokratische Partei Deutschlands (SPD)",
}
