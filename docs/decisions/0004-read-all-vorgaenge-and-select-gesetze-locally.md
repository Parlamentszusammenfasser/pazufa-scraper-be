---
status: accepted
date: 2026-12-23
---

# Read all Vorgänge and select the Gesetze locally

## Context and Problem Statement

The API can filter by Vorgangstyp. But it answers an unknown value with an empty list instead of an error, so we would not notice if PARDOK renames
a value: the Gesetze would just be missing. The Vorgangstyp is not reliable either. The "Volksentscheid Baum" (V-435044) had two Lesungen and was
published as Gesetz, but is listed as "Unterrichtung". How do we find all Gesetze and notice changes?

## Considered Options

* Read all Vorgänge of a Wahlperiode and select on our own
* Filter by Vorgangstyp

## Decision Outcome

Chosen option: "Read all Vorgänge", because it is cheap. A complete Wahlperiode (WP 19: 22,895 Vorgänge) takes 115 requests and about 15 seconds.

A Gesetz is every Vorgang with a Gesetzentwurf or a Lesung. For WP 19, that results in the 317 Gesetze found by Vorgangstyp plus V-435044.
Vorgangstypen, Dokumentarten and Dokumenttypen that are not listed in `known_values.py` are reported in the log.

### Consequences

* Good, because renamed or new values are noticed instead of silently dropping Gesetze.
* Bad, because `known_values.py` has to be extended from time to time.
* Bad, because the Beratungsstand remains a blind spot: it is not part of the answers, but only available as filter. As a substitute, we report a
  published II. or III. Lesung without outcome. We could ask the Abgeordnetenhaus to add the Beratungsstand to the answers.
* Neutral, because the backend has no order of Stationen for `gg-land-volk` in Berlin. A Volksbegehren is submitted as `gg-land-parl`.
