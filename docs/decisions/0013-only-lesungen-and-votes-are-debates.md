---
status: accepted
date: 2026-12-23
---

# Only submit Lesungen and votes as debates of the Plenum

## Context and Problem Statement

Besides the Lesungen, PARDOK lists a "Behandlung im Plenum". Mostly, the debate was postponed, the Ausschussüberweisung changed or the Gesetz withdrawn.
The only fitting Stationstyp is `parl-vollvlsgn`, which is also the one of a Lesung, and the website counts every such Station as Lesung. So V-355648
seemed to have three Lesungen instead of two. In WP 11 to 20, this affects 88 Gesetze.

## Considered Options

* Submit a Behandlung only if the Plenum voted on the Gesetz
* Submit every Behandlung that was not postponed
* Submit none

## Decision Outcome

Chosen option: "Only if the Plenum voted on the Gesetz". It is submitted as II. Lesung then, or as III. one if there was a II. Lesung before. If the
Gesetz was withdrawn, only the outcome becomes a Station. A Behandlung without outcome is dropped.

### Consequences

* Good, because every debate we submit is a Lesung.
* Neutral, because we count a vote as Lesung even if the Plenarprotokoll does not. This affects 4 of the 6 Gesetze with such a vote: they were on the
  Konsensliste or voted on as Beschlussempfehlung. The Plenarprotokolle of the other two (V-2008, V-333187) call it II. Lesung.
* Neutral, because Ausschussberatungen before and after a dropped Behandlung are merged if they are of the same Ausschuss.
* Bad, because the Plenarprotokoll of a dropped Behandlung is not part of the Vorgang anymore.
