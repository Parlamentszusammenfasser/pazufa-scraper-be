---
status: accepted
date: 2027-01-02
---

# A failing PARDOK API is no failure of the run

## Context and Problem Statement

If the PARDOK API does not work, e.g. during maintenance, the run was aborted with a traceback and exit code 1. But there is usually nothing to fix, and
the next run catches up. It should be visible that the scraper ran but could not do anything.

## Considered Options

* Log it, push metrics and end with exit code 0, for every error of the API
* The same, but only for temporary problems
* Keep the error

## Decision Outcome

Chosen option: "Log it, push metrics and end with exit code 0, for every error of the API", because it is simple and does not depend on how PARDOK
behaves during an outage. The metrics report 0 Vorgänge and leave out `last_success_timestamp_seconds`. They are added to the previous ones instead of
replacing them, so the Pushgateway keeps the time of the last success.

### Consequences

* Good, because the metrics show that the scraper ran, and a long outage is still noticed by the time of the last success.
* Bad, because a wrong API key does not lead to an exit code either. It is only in the log.
* Bad, because pazufa-metrics-client can not add metrics, so we use its internals for that.
