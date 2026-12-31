---
status: accepted
date: 2026-12-29
---

# Look for Ausschussprotokolle that PARDOK does not link

## Context and Problem Statement

The API misses some Ausschussprotokolle or only links their preliminary version (`-vorab`), although the final one is published at the usual address
(D7 in the [list of findings](../pardok-feedback.md)). In WP 19, this affects 21 PDFs of 9 Gesetze.

## Considered Options

* Ask the server for the Protokolltypen that are not linked
* List the missing PDFs as corrections of the Wahlperiode
* Only use what the API links

## Decision Outcome

Chosen option: "Ask the server", as the scraper based on Scrapy did. The address is derived from a linked Protokoll of the same Sitzung by replacing
its typ. A final version replaces the preliminary one.

### Consequences

* Good, because new gaps are closed without any change of the code.
* Bad, because most of the requests are in vain: usually there is no Wortprotokoll. In WP 19, these are about 250 requests, at most every 7 days.
* Bad, because a Sitzung without any linked Protokoll is still missing. There is nothing to derive the address from.
