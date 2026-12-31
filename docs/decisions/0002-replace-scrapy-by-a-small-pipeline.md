---
status: accepted
date: 2026-12-22
---

# Replace Scrapy by a small pipeline

## Context and Problem Statement

Until WP 19, we used Scrapy to process an XML export of PARDOK. For WP 20, we switch to the
[PARDOK API](https://pardok.parlament-berlin.de/portala/opendata.tt.html), which delivers structured JSON. There are no pages to crawl and no links to
follow. Does Scrapy still make sense, and what about its pipelines?

## Considered Options

* Own pipeline on top of httpx
* Keep Scrapy and request the API with a spider
* A script without pipeline

## Decision Outcome

Chosen option: "Own pipeline on top of httpx". A fixed sequence of steps per Vorgang fits our problem well, so we keep that. What Scrapy adds on top
(scheduling, link extraction, middlewares) is not needed anymore, and we would have to work around it.

A step is a class with an async `process(item)` method that gets its dependencies as arguments. Vorgänge are processed one after another.

### Consequences

* Good, because the steps can be tested without a framework.
* Good, because a failure only affects a single Vorgang, and the order of the steps is visible in one place (`create_steps` in `run.py`).
* Bad, because we maintain retries, delays and statistics on our own (`http.py`, `stats.py`).
* Neutral, because processing in sequence is slower than in parallel. This only matters for the first run of a Wahlperiode, and PARDOK gets less load.
