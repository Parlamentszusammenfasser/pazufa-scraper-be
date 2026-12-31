---
status: accepted
date: 2026-12-25
---

# Remove the notification on Mattermost

## Context and Problem Statement

Every run sent its counters, notices and the reason of an abort to Mattermost. The metrics
([ADR-0014](0014-push-metrics-after-a-complete-run.md)) and the log in Loki ([ADR-0015](0015-ship-logs-to-loki.md)) contain the same and more.

## Considered Options

* Remove Mattermost
* Only send errors to Mattermost

## Decision Outcome

Chosen option: "Remove Mattermost", because Grafana is enough and a single place to look at.

### Consequences

* Good, because there is less code and one token less.
* Bad, because nobody is notified. Somebody has to look at Grafana, or an alert has to be set up there.
