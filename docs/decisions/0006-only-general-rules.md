---
status: superseded by ADR-0010
date: 2026-12-22
---

# Only use rules that hold for every Vorgang

## Context and Problem Statement

For WP 19, we collected many rules and fixes for mistakes in the data of single Vorgänge, e.g. wrong links or typos in the name of an Ausschuss. They
made the code hard to understand, and nobody knows whether they are still needed. What do we do with them in WP 20?

## Considered Options

* Drop them and only keep general rules
* Keep all of them
* Move them to a separate list of corrections

## Decision Outcome

Chosen option: "Drop them". `rules.py` only contains rules that follow from how PARDOK documents a legislative process, e.g. that a
Beschlussempfehlung belongs to the previous Beratung of the same Ausschuss. Mistakes in the data of a single Vorgang should be reported to the
Abgeordnetenhaus.

### Consequences

* Good, because there are only few rules, and all of them can be explained without an example.
* Bad, because the backend rejects some Vorgänge with incorrect data. For WP 19, 317 of 318 are accepted. V-435029 is rejected, and V-377997 can only
  be submitted once.
* Bad, because typos can lead to a wrong Ausschuss. In WP 19, this affects three Beschlussempfehlungen.
