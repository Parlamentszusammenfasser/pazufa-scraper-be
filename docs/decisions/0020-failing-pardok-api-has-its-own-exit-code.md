---
status: accepted
date: 2027-01-02
---

# A failing PARDOK API has its own exit code

## Context and Problem Statement

If the PARDOK API does not work, e.g. during maintenance, the run was aborted with a traceback and exit code 1. But there is usually nothing to fix,
and the next run catches up. It should be visible that the scraper ran but could not do anything, and distinguishable from a problem of the scraper.

## Considered Options

* Log it, push metrics and end with a special exit code, for every error of the API
* The same with exit code 0
* The same, but only for temporary problems
* Keep the traceback and exit code 1

## Decision Outcome

Chosen option: "Log it, push metrics and end with a special exit code, for every error of the API", because it is simple, does not depend on how
PARDOK behaves during an outage, and whoever starts the scraper can decide what to do. The code is 69, `EX_UNAVAILABLE` of sysexits.h. The metrics
report 0 Vorgänge and leave out `last_success_timestamp_seconds`. They are added to the previous ones instead of replacing them, so the Pushgateway
keeps the time of the last success.

### Consequences

* Good, because the metrics show that the scraper ran, and a long outage is still noticed by the time of the last success.
* Neutral, because a scheduler reports such a run as failed unless it knows the code.
* Bad, because a wrong API key has the same exit code as an outage. Only the log tells the difference.
* Bad, because pazufa-metrics-client can not add metrics, so we use its internals for that.
