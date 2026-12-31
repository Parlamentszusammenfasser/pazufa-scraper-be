---
status: accepted
date: 2026-12-23
---

# A published Gesetz counts as accepted

## Context and Problem Statement

Whether a Gesetz was accepted is derived from the Beratungsstand of the Lesung. If PARDOK does not know it, there is no Station for the acceptance.
Without Gesetz- und Verordnungsblatt that is fine, the Station is added as soon as PARDOK knows the outcome. But the backend rejects a Vorgang with a
publication and without acceptance.

## Considered Options

* Count the last Lesung as "Angenommen" if the Gesetz was published
* Submit the Vorgang as it is and accept the rejection

## Decision Outcome

Chosen option: "Count as Angenommen", because a Gesetz is not published in the Gesetz- und Verordnungsblatt without being accepted. The rule only applies
if PARDOK knows no outcome at all, and it is reported.

### Consequences

* Good, because a gap in the data does not block a Gesetz that is already in force.
* Neutral, because it is only a safeguard. In WP 19, it affects one Gesetz (V-384190).
