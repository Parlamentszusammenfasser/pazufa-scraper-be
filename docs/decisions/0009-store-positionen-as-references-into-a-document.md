---
status: proposed
date: 2026-12-23
---

# Store Positionen as references into a document

## Context and Problem Statement

PARDOK documents each step of a Vorgang as a Position with its own id, pages, speakers and abstract. Many Positionen, even of different Vorgänge, refer to
the same PDF, because a Plenarsitzung or an Ausschusssitzung covers many topics. At the backend, a document is global and recognized by the hash of its
PDF, or by its typ, number and date. So the metadata of a Position has no place there: if several Vorgänge share a PDF, the last one submitted overwrites title and summary of the others.

**This is not decided yet, and it requires a change of the backend.** Currently, pages, speakers and abstract are not submitted.

## Considered Options

* Store a reference (id, pages, speakers, abstract) at the link between Station and document
* Submit a separate document per Position, distinguished by `subdoc_id`
* Add links to the pages (`#page=N`) to `additional_links`

## Decision Outcome

Proposed option: "Store a reference at the link between Station and document", because it describes the data as it is: one PDF is one document, and a
Position is a place in it.

### Consequences

* Good, because every Vorgang can show the relevant pages and its own summary of a shared Protokoll.
* Bad, because the link between Station and document has no fields of its own yet, so the backend has to be extended first.

## Pros and Cons of the Other Options

### Separate document per Position

* Bad, because it also requires a change of the backend: `subdoc_id` can be submitted already, but documents with the same typ, number and date are
  merged regardless of it.
* Bad, because the same full text would be stored many times.

### Links to the pages

* Good, because it only affects the scraper and could serve as an interim solution.
* Bad, because it does not solve the overwritten metadata.
* Neutral, because it has not been checked yet how printed page numbers map to the pages of a PDF.
