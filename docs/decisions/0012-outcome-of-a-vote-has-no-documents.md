---
status: accepted
date: 2026-12-23
---

# The outcome of a vote has no documents

## Context and Problem Statement

If a Gesetz is accepted, rejected or withdrawn, this becomes a Station of its own right after the Lesung. It used to carry the same documents as the
Lesung, i.e. the Plenarprotokoll and Änderungsanträge, so they were listed twice.

PARDOK has dedicated PDFs for a Beschluss of the Plenum (e.g. `p19-073bs2573.pdf`), but usually not for a Gesetz: in WP 19, only 2 of 205 published
Gesetze have one with their own Drucksachennummer. The others listed at a Lesung belong to different topics of the same Sitzung.

## Considered Options

* Submit the Station without documents
* Keep the documents of the Lesung
* Use the PDF of the Beschluss where it exists

## Decision Outcome

Chosen option: "Submit the Station without documents", because the vote is part of the Plenarprotokoll, which belongs to the Lesung.

### Consequences

* Good, because every document belongs to the Station it is about.
* Good, because the outcome is still recognized if a document is added to the Lesung. The backend matches Stationen without documents by typ and
  Gremium, which is unambiguous since there is at most one outcome per Vorgang (checked for WP 11 to 20).
* Bad, because the backend does not recognize an outcome that was submitted with documents before. It would become a second one, so the backend rejects
  the Vorgang. Backends with such data have to be reset.
