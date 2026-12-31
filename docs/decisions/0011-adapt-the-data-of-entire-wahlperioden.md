---
status: accepted
date: 2026-12-23
---

# Adapt the data of entire Wahlperioden

## Context and Problem Statement

[ADR-0010](0010-corrections-per-wahlperiode.md) only covers mistakes of single Vorgänge. In older Wahlperioden, PARDOK documents some things differently
for all of them: up to WP 15, there is no Beratungsstand, but the Erläuterung of a Lesung contains the outcome. Some Wahlperioden have systematically
broken links. How do we handle that?

## Considered Options

* A correction that adapts all Positionen of a Wahlperiode
* A general rule for all Wahlperioden
* A correction for each affected Position

## Decision Outcome

Chosen option: "Adapt all Positionen". `AdaptPositionen` contains a function that gets a Position and returns the adapted one. Functions needed by several
Wahlperioden have their own module in `corrections/`, and each Wahlperiode lists the ones it needs.

A general rule would be wrong: in WP 19, the Erläuterung of V-443877 contains "Annahme" as part of the title of an Entschließung.

### Consequences

* Good, because a peculiarity of an old Wahlperiode can not affect the current one.
* Good, because hundreds of outcomes do not have to be listed one by one.
* Bad, because it is not reported if an adaptation is not needed anymore.
