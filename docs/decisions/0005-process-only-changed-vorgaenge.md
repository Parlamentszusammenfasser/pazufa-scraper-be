---
status: accepted
date: 2026-12-22
---

# Process only changed Vorgänge, based on a fingerprint

## Context and Problem Statement

Processing a Vorgang is expensive: PDFs, text extraction, LLM. Most Vorgänge do not change from one run to the next. How do we find those that did?

## Considered Options

* Load the complete list and compare a fingerprint of the data
* Use the filter `f.aktualisiert` of the API
* Process everything in every run and rely on the cache

## Decision Outcome

Chosen option: "Compare a fingerprint", because the filter would miss updates. The timestamp of a Vorgang does not change if a document is added, e.g.
the Gesetz- und Verordnungsblatt. Loading the list is cheap, see [ADR-0004](0004-read-all-vorgaenge-and-select-gesetze-locally.md).

The fingerprint covers the data of PARDOK. It is compared together with the LLM model and `PROCESSING_VERSION`, and only saved after the backend accepted the Vorgang and if
nothing failed temporarily, separately for every backend. After 7 days, a Vorgang is processed again anyway, because PARDOK can replace a PDF without
any trace in the API.

### Consequences

* Good, because errors heal themselves: whatever was not accepted is tried again.
* Bad, because the state has to match the backend. After a backend was reset, `--full` is required.
* Bad, because `PROCESSING_VERSION` has to be increased by hand if the way a Vorgang is built changes.
