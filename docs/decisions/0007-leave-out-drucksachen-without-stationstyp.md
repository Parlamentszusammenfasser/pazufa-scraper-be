---
status: accepted
date: 2026-12-23
---

# Leave out Drucksachen without fitting Stationstyp

## Context and Problem Statement

Some Drucksachen of a Gesetz are not a step of the legislative process, e.g. a Mitteilung zur Kenntnisnahme or an Entschließungsantrag. The only
Stationstyp left for them is `sonstig`. But the backend rejects the entire Vorgang if it contains such a Station. A single Drucksache is enough, and the
Gesetz is missing or not updated anymore.

## Considered Options

* Leave out the Drucksache and report it
* Submit it as `sonstig` and accept the rejection
* Add it to another Station

## Decision Outcome

Chosen option: "Leave out and report", because an incomplete Gesetz is more useful than none. We do not add it to another Station, since there is no
general rule which one that should be.

### Consequences

* Good, because unknown kinds of Drucksachen can not block a Gesetz.
* Bad, because the documents are missing at PaZuFa. In WP 19, this affected one Gesetz (V-443877) with seven Drucksachen. Since 2026-12-29, a
  correction adds its four Entschließungsanträge to the I. Lesung and leaves out the three Mitteilungen zur Kenntnisnahme without reporting them.
* Neutral, because this can be revisited if the backend accepts `sonstig`.
