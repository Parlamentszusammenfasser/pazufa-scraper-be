---
status: accepted
date: 2026-12-23
---

# Record architecture decisions

## Context and Problem Statement

Many details of this scraper only make sense if you know how PARDOK and the PaZuFa backend behave. The README describes how things work, but not why
they are that way and what else was considered. How do we keep that knowledge?

## Considered Options

* Architectural Decision Records in the format of [MADR](https://adr.github.io/madr/)
* Commit messages and issues only

## Decision Outcome

Chosen option: "MADR", because the records are plain Markdown files next to the code and are reviewed together with it.

* Every decision gets its own file `docs/decisions/NNNN-title-with-dashes.md`, numbered consecutively.
* We use a short version of the template: context, options, outcome and consequences.
* An accepted record is not rewritten. If we change our mind, a new one is added and the old one gets the status `superseded by ADR-NNNN`.

### Consequences

* Good, because a decision can be questioned later on without repeating the research.
* Bad, because somebody has to write the record.
