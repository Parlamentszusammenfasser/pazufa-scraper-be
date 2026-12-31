---
status: accepted
date: 2026-12-25
---

# Ship the log to Loki

## Context and Problem Statement

The metrics ([ADR-0014](0014-push-metrics-after-a-complete-run.md)) tell how many Vorgänge failed, but not which ones and why. An aborted run has no
metrics at all.

## Considered Options

* Ship the entire log to Loki
* Ship only errors
* Collect std err outside of the scraper

## Decision Outcome

Chosen option: "Ship the entire log to Loki", because an error is easier to understand with the lines before it, and it works the same way wherever
the scraper runs. This always includes the debug logs of our package, `--log-level` is only for std err: they are needed after something went wrong,
and then it is too late to switch them on. The labels are the ones of the BW scraper, so a dashboard fits both.

### Consequences

* Good, because metrics and errors are in one place, Grafana.
* Good, because problems with Loki do not affect the run. Shipping stops if a push still fails after a few attempts.
* Bad, because a first run of an entire Wahlperiode ships more than 20,000 lines.
* Bad, because up to 30 seconds of the log are lost if the process is killed.
