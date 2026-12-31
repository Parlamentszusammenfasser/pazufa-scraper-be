---
status: accepted
date: 2026-12-29
---

# Do not summarize Protokolle

## Context and Problem Statement

A Plenar- or Ausschussprotokoll covers many topics, so several Vorgänge share it. We summarized the part about one Vorgang, but the backend only stores
one summary of each typ per document, and so does our cache. All Vorgänge showed the same summary, which was about the wrong Gesetz for most of them.
In WP 19, several Gesetze share 85 of 89 Plenarprotokolle and 294 of 1,057 Ausschussprotokolle.

## Considered Options

* Do not summarize Protokolle
* Summarize the entire Sitzung, independent of the Vorgang
* Store a summary per Vorgang and Protokoll, e.g. in `Vorgang.zusammenfassung`

## Decision Outcome

Chosen option: "Do not summarize Protokolle", because no summary is better than a wrong one. Summaries that are already cached are not submitted
either. Drucksachen and the Gesetz- und Verordnungsblatt are still summarized. This can be revisited if the backend is able to store a summary per
Vorgang and document, see [0009](0009-store-positionen-as-references-into-a-document.md).

### Consequences

* Good, because nobody reads a summary about another Gesetz anymore.
* Good, because it saves the calls of the LLM for the longest documents.
* Bad, because the debates have no summary, not even if only one Gesetz refers to the Protokoll.
* Bad, because the backend keeps the summaries it already has. It never deletes them if they are missing in a submission.
