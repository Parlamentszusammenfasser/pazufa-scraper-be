---
status: accepted
date: 2026-12-25
---

# Push metrics once after a complete run

## Context and Problem Statement

All scrapers should report the same metrics to Prometheus, so they can be compared and a missing run is noticed. The scraper is a short-lived job, so
Prometheus can not collect them itself.

## Considered Options

* Push once at the end with pazufa-metrics-client
* Push during the run
* Use prometheus-client directly

## Decision Outcome

Chosen option: "Push once at the end with pazufa-metrics-client", because it defines the names shared by all scrapers, and every push replaces the
previous one.

An aborted run pushes nothing (except if the PARDOK API fails, see [ADR-0020](0020-failing-pardok-api-has-its-own-exit-code.md)), so the time of the
last success gets old. A failed push is only logged. The costs of the LLM are the ones reported by the provider. The price list of litellm is only the
fallback, because it does not know our default model. Incomplete costs are not pushed.

### Consequences

* Good, because `Stats` stays the only place that counts, `metrics.py` translates it.
* Neutral, because the scraper deliberately sends no GET requests to the backend. New Stationen and documents are therefore not counted.
* Bad, because the numbers of an aborted run are only in the log.
* Bad, because the client is not on PyPI. It is pinned to a commit, and building the image and the CI need git.
