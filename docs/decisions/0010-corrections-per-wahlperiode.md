---
status: accepted
date: 2026-12-23
---

# Correct mistakes of PARDOK per Wahlperiode

## Context and Problem Statement

[ADR-0006](0006-only-general-rules.md) dropped all fixes for single Vorgänge. As a result, the backend rejects Gesetze with incorrect data until PARDOK
fixes it, and some documents end up at a wrong Ausschuss or date. Every Wahlperiode will have such cases. How do we handle them without mixing them
with the general rules?

## Considered Options

* Correct the data right after loading, with one file per Wahlperiode
* Add rules per Wahlperiode to the general ones in `rules.py`
* Keep reporting mistakes only

## Decision Outcome

Chosen option: "Correct the data right after loading", because all known cases are mistakes in the data, not a different legislative process.

* `corrections/wp<number>.py` lists the corrections of a Wahlperiode. A run only uses the ones of its Wahlperiode.
* A correction leaves out a Position or replaces one of its values, identified by the ids of PARDOK.
* A replacement states the wrong value. If PARDOK delivers a different one, it is not applied but reported, so nobody has to remember to remove it.
* `rules.py` still only contains rules that hold for every Vorgang.

### Consequences

* Good, because the general code does not know about special cases, and a Wahlperiode can not affect another one.
* Good, because the fingerprint is computed afterwards. A new correction only leads to processing the affected Vorgänge again.
* Bad, because a left out Position can not be recognized as fixed, unless PARDOK removes it.
* Neutral, because mistakes still have to be reported to the Abgeordnetenhaus.
* Neutral, because rules per Wahlperiode are not possible. We need a new decision if the process itself ever differs.
