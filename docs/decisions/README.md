# Architectural Decision Records

Why this scraper is built the way it is. The format is explained in [ADR-0001](0001-record-architecture-decisions.md).

| ADR | Decision | Status |
| -- | -- | -- |
| [0001](0001-record-architecture-decisions.md) | Record architecture decisions | accepted |
| [0002](0002-replace-scrapy-by-a-small-pipeline.md) | Replace Scrapy by a small pipeline | accepted |
| [0003](0003-generate-the-pardok-api-client.md) | Generate the client for the PARDOK API | accepted |
| [0004](0004-read-all-vorgaenge-and-select-gesetze-locally.md) | Read all Vorgänge and select the Gesetze locally | accepted |
| [0005](0005-process-only-changed-vorgaenge.md) | Process only changed Vorgänge, based on a fingerprint | accepted |
| [0006](0006-only-general-rules.md) | Only use rules that hold for every Vorgang | superseded by [0010](0010-corrections-per-wahlperiode.md) |
| [0007](0007-leave-out-drucksachen-without-stationstyp.md) | Leave out Drucksachen without fitting Stationstyp | accepted |
| [0008](0008-publication-counts-as-acceptance.md) | A published Gesetz counts as accepted | accepted |
| [0009](0009-store-positionen-as-references-into-a-document.md) | Store Positionen as references into a document | proposed |
| [0010](0010-corrections-per-wahlperiode.md) | Correct mistakes of PARDOK per Wahlperiode | accepted |
| [0011](0011-adapt-the-data-of-entire-wahlperioden.md) | Adapt the data of entire Wahlperioden | accepted |
| [0012](0012-outcome-of-a-vote-has-no-documents.md) | The outcome of a vote has no documents | accepted |
| [0013](0013-only-lesungen-and-votes-are-debates.md) | Only submit Lesungen and votes as debates of the Plenum | accepted |
| [0014](0014-push-metrics-after-a-complete-run.md) | Push metrics once after a complete run | accepted |
| [0015](0015-ship-logs-to-loki.md) | Ship the log to Loki | accepted |
| [0016](0016-remove-mattermost.md) | Remove the notification on Mattermost | accepted |
| [0017](0017-derive-flags-and-environment-variables-from-config.md) | Derive flags and environment variables from the config | accepted |
| [0018](0018-look-for-protokolle-that-are-not-linked.md) | Look for Ausschussprotokolle that PARDOK does not link | accepted |
| [0019](0019-do-not-summarize-protokolle.md) | Do not summarize Protokolle | accepted |
| [0020](0020-failing-pardok-api-has-its-own-exit-code.md) | A failing PARDOK API has its own exit code | accepted |
