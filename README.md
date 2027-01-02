<div align="center">

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)
&nbsp;&nbsp;
[![Python](https://img.shields.io/badge/Python-3.15+-blue.svg)](https://www.python.org/)
[![Pydantic v2](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/pydantic/pydantic/main/docs/badge/v2.json)](https://pydantic.dev)
&nbsp;&nbsp;
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![ty](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ty/main/assets/badge/v0.json)](https://github.com/astral-sh/ty)
[![prek](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/j178/prek/master/docs/assets/badge-v0.json)](https://github.com/j178/prek)
&nbsp;&nbsp;
[![CI: Quality Control](https://ci.codeberg.org/api/badges/16670/status.svg?workflow=quality-control)](https://ci.codeberg.org/repos/16670)
[![CI: Build Docker](https://ci.codeberg.org/api/badges/16670/status.svg?workflow=build-and-publish-image)](https://ci.codeberg.org/repos/16670)
&nbsp;&nbsp;
[![Docker Image Latest](https://img.shields.io/docker/v/sejaeger/pazufa-scraper-be?label=Docker-latest)](https://hub.docker.com/r/sejaeger/pazufa-scraper-be/tags)
[![Docker Image Latest Tag](https://img.shields.io/docker/v/sejaeger/pazufa-scraper-be?sort=semver&label=Docker)](https://hub.docker.com/r/sejaeger/pazufa-scraper-be/tags)

</div>

---

# `pazufa-scraper-be` — Abgeordnetenhaus von Berlin

A scraper for the [Abgeordnetenhaus von Berlin](https://www.abgeordnetenhaus-berlin.de/) parliament, part of the
[Parlamentszusammenfasser](https://codeberg.org/PaZuFa/parlamentszusammenfasser) (PaZuFa) platform
([pazufa.de](https://pazufa.de)).

It loads the Gesetze of a Wahlperiode from the [PARDOK API](https://pardok.parlament-berlin.de/portala/opendata.tt.html), enriches them with
the text and a summary of their documents and submits them to the PaZuFa backend.

Built with [httpx](https://www.python-httpx.org/) (HTTP), [pydantic](https://docs.pydantic.dev/) (data validation),
[xberg](https://xberg.io/) (PDF extraction), and
[pazufa-corelib](https://codeberg.org/PaZuFa/pazufa-scraper-core) (pazufa backend api client & LLM summaries).

---

## Setup

Requires Python 3.15+.

```bash
uv sync
```

## Usage

```bash
# process new and changed Gesetze of the current Wahlperiode
PAZUFA_PARDOK_API_KEY=... uv run pazufa-scraper-be
```

Every setting is an environment variable and a flag of the same name: `PAZUFA_API_URL` is `--api-url`. There are two exceptions:

- Tokens, keys, passwords and their username have no flag, because it would end up in the shell history and the process list.
- `--full` has no environment variable.

If both are set, the flag wins. An empty variable counts as not set, and an empty flag resets a setting to its default. `--help` lists all of them.
Only the first one is required, setting a token activates a feature.

| Flag | Env Var | Default | Description |
| -- | -- | -- | -- |
| | `PAZUFA_PARDOK_API_KEY` | | **Required.** Key for the PARDOK API. A public one is published on the [open data page](https://pardok.parlament-berlin.de/portala/opendata.tt.html), it is replaced from time to time. |
| `-w`, `--wahlperiode` | `PAZUFA_WAHLPERIODE` | `20` | Set which Wahlperiode to process. |
| `--full` | | | Process all Gesetze, even if they did not change. |
| `--log-level` | `PAZUFA_LOG_LEVEL` | `INFO` | Set log level for std err. `DEBUG` explains every step, see [Debug logs](#debug-logs). [Loki](#logs) always gets them. |
| | `PAZUFA_API_TOKEN` | | Activates submission to PaZuFa API. Used for authentication and is handed out by backend developer/hoster. |
| `--api-url` | `PAZUFA_API_URL` | `http://localhost:8080` | Used to point to a certain backend/API (local, staging, prod). |
| | `PAZUFA_LLM_TOKEN` | | Activates generation of summaries and short titles using LLM. Plenar- and Ausschussprotokolle are not summarized, see [ADR 0019](docs/decisions/0019-do-not-summarize-protokolle.md). |
| `--llm-model` | `PAZUFA_LLM_MODEL` | `openrouter/mistralai/mistral-small-2603` | Choose which model to use from [openrouter.ai](https://openrouter.ai/models?input_modalities=text). |
| `--llm-timeout` | `PAZUFA_LLM_TIMEOUT` | `300` | Timeout for LLM API calls in seconds. |
| `--debug`, `--no-debug` | `PAZUFA_DEBUG` | `False` | Activates debug mode. Saves the payload of every built Vorgang as JSON to `.debug/<start of run>/<Vorgang id>.json`, e.g. to inspect or compare end-to-end test runs. |
| `--debug-include-volltext`, `--no-debug-include-volltext` | `PAZUFA_DEBUG_INCLUDE_VOLLTEXT` | `False` | Only relevant in debug mode. Keep the (large) `volltext` of the Dokumente in the JSON files. |
| | `PAZUFA_OBSERVABILITY_USERNAME` | | User of the Pushgateway and Loki. Together with the password, it activates pushing metrics to Prometheus and shipping logs to Loki, see [Metrics](#metrics) and [Logs](#logs). |
| | `PAZUFA_OBSERVABILITY_PASSWORD` | | Password of this user. Nothing is pushed if one of them is missing. |
| `--prometheus-url` | `PAZUFA_PROMETHEUS_URL` | `http://localhost:9091` | Pushgateway URL. |
| `--loki-url` | `PAZUFA_LOKI_URL` | `http://localhost:3100` | Loki URL. |
| `--cache-dir` | `PAZUFA_CACHE_DIR` | `.cache` | Directory of the [cache](#cache). |
| `--state-dir` | `PAZUFA_STATE_DIR` | `.cache/state` | Directory of the [state](#incremental-updates). Does not follow `--cache-dir`. |
| `--debug-dir` | `PAZUFA_DEBUG_DIR` | `.debug` | Directory for the files of the debug mode. |

To add a setting, add a field to `Config` in [config.py](./pazufa_scraper_be/config.py). Flag, environment variable and help are derived from it.

### Deployment

All URLs of our own services point to a local setup by default. A staging or live deployment has to set them explicitly:

```bash
PAZUFA_API_URL=...  # the staging or live backend
PAZUFA_PROMETHEUS_URL=https://prom.pazufa.de/
PAZUFA_LOKI_URL=https://loki.pazufa.de/
```

A forgotten Prometheus or Loki URL does not stop the run. It only leaves a message on std err, and nothing shows up in Grafana.

### Docker

```bash
docker build -t pazufa-scraper-be .
docker run --rm \
    -v "$(pwd)/.cache:/scraper/.cache" \
    -e PAZUFA_PARDOK_API_KEY=... \
    pazufa-scraper-be --wahlperiode 20
```

Use `-e` for further environment variables. Services running on the host are available at `host.docker.internal` instead of `localhost`,
e.g. `PAZUFA_API_URL=http://host.docker.internal:8080`.

### Typical runs

```bash
# only look at the result: no submission, one JSON file per Vorgang in .debug/
PAZUFA_PARDOK_API_KEY=... PAZUFA_DEBUG=1 uv run pazufa-scraper-be

# submit new and changed Gesetze to a local backend
PAZUFA_PARDOK_API_KEY=... PAZUFA_API_TOKEN=... uv run pazufa-scraper-be

# do not submit anything, even if PAZUFA_API_TOKEN is exported in this shell
PAZUFA_API_TOKEN= uv run pazufa-scraper-be

# submit everything again, e.g. after the backend was reset
PAZUFA_PARDOK_API_KEY=... PAZUFA_API_TOKEN=... uv run pazufa-scraper-be --full
```

The first run of a Wahlperiode downloads all PDFs with a delay of one second in between, so it can take a while. Later runs use the cache.

## How it works

The reasons behind the most important decisions are documented as [ADRs](./docs/decisions/README.md).

```text
PARDOK API ──> select Gesetze ──> skip unchanged ──> pipeline, one Vorgang after another ──> PaZuFa backend
                                                     1. FindProtokolle
                                                     2. DownloadDocuments
                                                     3. ExtractText
                                                     4. SummarizeText      (only with PAZUFA_LLM_TOKEN)
                                                     5. CreateShortTitel   (only with PAZUFA_LLM_TOKEN)
                                                     6. BuildVorgang
                                                     7. DumpVorgang        (only with PAZUFA_DEBUG)
                                                     8. SubmitVorgang      (only with PAZUFA_API_TOKEN)
```

A step is a class with an async `process(item)` method that gets its dependencies as arguments and changes the item. If a step fails, the remaining
steps are skipped for this Vorgang, but the others are still processed. A failed download or LLM call does not stop a Vorgang: it is submitted
without the missing part and processed again in the next run.

```text
pazufa_scraper_be
├── __main__.py         # command line interface
├── config.py           # settings from flags and environment variables
├── run.py              # wires everything together
├── state.py            # remembers what the backend accepted
├── cache.py            # PDFs, texts and LLM results
├── llm.py              # LLM connector that knows the costs
├── loki.py             # ships the log to Loki
├── metrics.py          # Prometheus metrics at the end of a run
├── corrections/        # mistakes in the data of PARDOK, one file per Wahlperiode
├── pardok/             # everything specific to PARDOK
│   ├── source.py       # loads the Vorgänge and selects the Gesetze
│   ├── models.py       # our data model, independent of the API
│   ├── known_values.py # values PARDOK used so far
│   ├── api.py          # pagination and error handling
│   └── api_client/     # generated, do not edit
└── pipeline/
    ├── base.py         # runs a Vorgang through all steps
    ├── stats.py        # counters and notices of a run
    └── steps/
```

### Selecting the Gesetze

The API answers unknown values of a filter with an empty list instead of an error. So we do not filter by Vorgangstyp but read all Vorgänge of the
Wahlperiode and select on our own: **a Gesetz is every Vorgang with a Gesetzentwurf or a Lesung.** This also covers a Volksbegehren, which
PARDOK lists as "Unterrichtung". It is submitted as an ordinary Landesgesetz, because the backend has no order of Stationen for `gg-land-volk` in
Berlin.

The outcome of a debate (Beratungsstand, e.g. "Angenommen") is not part of the answers, but can be used as filter. That is why we additionally
load the Plenarprotokolle once per known Beratungsstand.

### From Positionen to Stationen

PARDOK documents each step of a Vorgang as a *Position* with its own id. Several Positionen, even of different Vorgänge, can refer to the same PDF.
[rules.py](./pazufa_scraper_be/pipeline/steps/build_vorgang/rules.py) defines which Positionen form a common Station:

| Position | What happens |
| -- | -- |
| "Behandlung im Plenum" without outcome | Dropped. It was postponed or only changed the Ausschussüberweisung, and the website would count it as Lesung. |
| "Behandlung im Plenum" with outcome | If the Gesetz was withdrawn, only the outcome becomes a Station. If it was accepted or rejected, it counts as II. Lesung, or as III. one if there was a II. Lesung before. |
| Assigned to another one by a correction | Belongs to that one, see below. |
| Änderungsantrag | Belongs to the next Lesung. Held back until its Protokoll is published. |
| Lesung listed several times | One Station per Lesung, unless an Ausschuss debated the Vorgang between two II. or III. Lesungen. |
| "I. und II. Lesung" | Two Stationen. All documents and the outcome belong to the II. Lesung, because the backend could not distinguish two Lesungen with the same Plenarprotokoll. |
| Ausschussberatungen of the same Ausschuss | One Station, unless the Plenum debated the Vorgang in between. |
| Beschlussempfehlung | Belongs to the previous Beratung of the same Ausschuss, or else is a Station of its own. |
| Several Gesetz- und Verordnungsblätter | One Station. |
| Ergänzung of a Gesetzentwurf | Belongs to the Gesetzentwurf. |

In addition

- the outcome of a vote becomes a Station of its own, right after the Lesung. Only the last Lesung counts. This Station has no documents, because the
  vote is part of the Plenarprotokoll, which belongs to the Lesung,
- a Drucksache without fitting Stationstyp is left out and reported, because the backend rejects the entire Vorgang if it contains a Station
  `sonstig`,
- the last Lesung counts as "Angenommen" if PARDOK does not know the outcome but the Gesetz was published in the Gesetz- und Verordnungsblatt,
- a document is left out until its PDF is published.

Only add rules that hold for every Vorgang. Mistakes in the data of a single Vorgang are corrected separately, see below.

### Corrections per Wahlperiode

Mistakes in the data of PARDOK are corrected right after loading, before anything else looks at the data. Each Wahlperiode has its own file, e.g.
[wp19.py](./pazufa_scraper_be/corrections/wp19.py), and a run only uses the one of its Wahlperiode. There are four kinds:

- `DropPosition` leaves out a Position.
- `DropVorgang` leaves out a Vorgang that is not a Gesetz.
- `ReplaceValue` replaces a value of a Position. It also contains the wrong value: if PARDOK delivers something else, the correction is not applied.
  Replace `belongs_to` to add the documents of a Position to the Station of a later one, e.g. an Entschließungsantrag to the I. Lesung.
- `AdaptPositionen` adapts all Positionen, if PARDOK documents something differently in the entire Wahlperiode. Wahlperioden can share it, e.g. up to
  WP 15 the outcome of a Lesung is part of the Erläuterung.

To add one, report the mistake in the [list for the Abgeordnetenhaus](./docs/pardok-feedback.md) and refer to its number in `reason`. For a new
Wahlperiode, create `wp<number>.py` and register it in [\_\_init\_\_.py](./pazufa_scraper_be/corrections/__init__.py). Only the affected Gesetze are
processed again. The backend never removes a Station, so a correction of an already submitted Gesetz can leave the wrong one behind.

### Incremental updates

Every run reads the list of all Vorgänge, which takes a few seconds, but only processes Gesetze that are new or changed since the backend accepted
them. The timestamps of the API are not used for that, because the one of a Vorgang does not change if one of its documents does. Instead, we compare
a fingerprint of all data. A Gesetz is also processed again

- if something failed temporarily (e.g. a download or the LLM) or the backend rejected it,
- after 7 days, because PARDOK can replace a PDF without any trace in the API,
- if the LLM model changes, or LLM usage is switched on or off,
- if `PROCESSING_VERSION` in [state.py](./pazufa_scraper_be/state.py) changes. **Increase it if you change how a Vorgang is built.**

The state is saved in `.cache/state/<backend>/<Wahlperiode>/`, so keep `.cache` between runs. It has one entry per accepted Gesetz with the
fingerprint, the LLM model and the `PROCESSING_VERSION`. To process a single Gesetz again, delete its two files, e.g. `V-438348.json` and
`.V-438348.metadata`. The subdirectory `failed_attempts/` is only used for the [metrics](#metrics). **Use `--full` after resetting a backend**,
otherwise it stays empty. Without `PAZUFA_API_TOKEN`, all Gesetze are processed and the state is neither used nor changed.

Nothing is ever deleted at the backend, neither a Vorgang nor a Station.

### Cache

`.cache/<Wahlperiode>/dokument/` contains a directory per PDF with the PDF itself, its text and the results of the LLM. A PDF used by several Vorgänge
is downloaded once. If PARDOK replaces a PDF, the previous files are moved to `.history/` and everything is created again.

Pages with (almost) no text are scans, only those are read with OCR. A text that is already cached is not extracted again. To do so, delete the `TEXT`
and `SUMMARY` files of the PDF, including the hidden ones, and run with `--full`.

PARDOK does not link all Ausschussprotokolle, or only their preliminary version (`-vorab`). `FindProtokolle` asks the server for the missing ones at
the usual address (`-bp`, `-ip`, `-wp`), at most every 7 days per PDF. A directory with nothing but `LAST_CHECKED` belongs to a Protokoll that does
not exist.

### What to look at after a run

The log ends with counters like `Vorgang/submit/accepted`. Rejections are logged with the answer of the backend. Those of a Vorgang whose
last Station is younger than 30 days are counted as `Vorgang/submit/pending`, because PARDOK often completes the data later. Nobody is
notified, so look at the [metrics](#metrics) and [logs](#logs) in Grafana.

The log also contains the following notices, somebody should have a look at them. If it turns out to be a problem of PARDOK, add it to the
[list of questions and requests for the Abgeordnetenhaus](./docs/pardok-feedback.md).

| Notice | What to do |
| -- | -- |
| Unknown Vorgangstyp, Dokumentart or Dokumenttyp | Check whether PARDOK renamed something we rely on. If not, add it to [known_values.py](./pazufa_scraper_be/pardok/known_values.py). |
| No Beratungsstand for a II. or III. Lesung | Check the Vorgang at PARDOK. This is the only hint at a new Beratungsstand. If there is one, add it to `Beratungsstand` in [models.py](./pazufa_scraper_be/pardok/models.py). |
| Drucksache was left out | Check whether it should be part of a Station, and add a rule if so. |
| Correction was not applied | PARDOK changed the data. Remove the correction if the mistake is fixed, and update its status in the list. |
| Vorgang is not listed as Gesetz anymore | Check whether it has to be removed from the backend by hand. |

If the PARDOK API fails for any reason, e.g. during maintenance, nothing is processed. This is logged as an error, the
[metrics](#metrics) are pushed with 0 Vorgänge, and the exit code is 69. The next run tries again. Every other reason to abort a run has exit code 1.

### Metrics

With `PAZUFA_OBSERVABILITY_USERNAME` and `PAZUFA_OBSERVABILITY_PASSWORD`, a run pushes its numbers with
[pazufa-metrics-client](https://codeberg.org/PaZuFa/pazufa-metrics-client). All names start with `pazufa_scraper_`:

| Metric | Labels | Meaning |
| -- | -- | -- |
| `entities_found` | `entity`, `state` | Vorgänge: `new` (never processed before), `changed` (PARDOK changed the data since the last attempt), `retried` (same data, but the last attempt did not succeed: rejected, dropped or a temporary problem) or `cached` (unchanged, not processed). Without state: invalid, left out by a correction or processed again although it succeeded with the same data (e.g. `--full`, after 7 days or a new `PROCESSING_VERSION`), and all of them if nothing is submitted. |
| `entities_submitted` | `entity`, `result`, `statuscode` | Vorgänge `accepted`, `rejected` or `pending`. The latter were rejected as well, but in the grace period, see [above](#what-to-look-at-after-a-run). Only `rejected` and `pending` have a `statuscode`, and there is only a value for those that occurred. |
| `entities_skipped` | `entity`, `reason` | Unchanged Vorgänge, and documents that were left out on purpose. |
| `entities_failed` | `entity`, `reason` | Vorgänge that could not be built, and documents without PDF or text. `not_found`: the PDF is still missing (404) four weeks after its date. Counted once per PDF, before that and without a date it is a `download_incorrect_status`. |
| `llmenrichment` | `entity`, `result`, `field` | Results of the LLM: summaries (`document`, no `field`) and short titles (`procedure`, `field` `Kurztitel`). Only with `PAZUFA_LLM_TOKEN`, like the next two. |
| `llm_tokens` | `type` | `prompt`, `completion` and `reasoning`, which is part of `completion`. |
| `llm_cost_usd` | `model` | Costs of all answers, also of those that were invalid and repeated. As reported by the provider, or else calculated with the price list of litellm. 0 if the LLM was not needed. Missing if the costs of an answer are unknown, which is logged. |
| `runtime_seconds` | | Duration of the run. |
| `info` | `version` | Always 1. |
| `last_success_timestamp_seconds` | | End of the last complete run. It does not change if the PARDOK API fails or the run is aborted, so an old value means that something is wrong. |

Unless stated otherwise, documents are counted once per Position referring to them. The metrics are grouped by Wahlperiode and environment, and each
push replaces the previous one of its group. If the PARDOK API fails, only the time of the last success and the metrics of the LLM are kept. The environment is derived from `PAZUFA_API_URL`: `production` for the hosts `pazufa.de` and
`api.pazufa.de`, and `staging` for `staging.pazufa.de` and `staging.api.pazufa.de`. It is `development` for `localhost`, `127.0.0.1` and
`host.docker.internal`, or without `PAZUFA_API_TOKEN`. Every other host is `unknown`.

### Logs

With `PAZUFA_OBSERVABILITY_USERNAME` and `PAZUFA_OBSERVABILITY_PASSWORD`, the log is also shipped to Loki, always including our
[debug logs](#debug-logs). It can be read in Grafana, e.g. with
`{job="pazufa_scraper", parliament="BE", level=~"WARNING|ERROR"}`. The labels are `job`, `scraper_uuid`, `parliament`, `environment` (see above) and
`level`. Everything else, like the id of a Vorgang, is part of the line.

The log is pushed every 30 seconds and at the end, also if the run is aborted by an error. If the process is killed, the last seconds are missing
in Loki, but not on std err. If a push fails because Loki is not available or overloaded, it is repeated up to three times. If that does not help, or if
Loki rejects it (e.g. wrong password), nothing is shipped anymore in this run. Tokens and passwords are replaced by `***`.

### Debug logs

`--log-level DEBUG` shows why a Vorgang looks the way it does: downloads, text extraction, LLM calls, applied rules and corrections, and the resulting
Stationen. Best used for a few Vorgänge, or filtered by the id of one:

```bash
PAZUFA_PARDOK_API_KEY=... uv run pazufa-scraper-be --log-level DEBUG 2>&1 | grep "V-1234"
```

It only affects this package, not the libraries it uses. In Loki, these lines have `level="DEBUG"`, no matter which `--log-level` is used.
Texts, prompts and answers of the LLM are never logged, only their size.

## Development

### Code Hygiene

If you want to make use of git hooks run

```bash
prek install
```

to install and

```bash
prek run --all-files
```

to run all hooks for all files.

For more fine-grained control use

```bash
# linting
prek run ruff-check --all-files
# formatting
prek run ruff-format --all-files
# type checking
prek run ty --all-files
# testing
prek run test --all-files
```

### Generating the PARDOK API client

The client in `pazufa_scraper_be/pardok/api_client` is generated from the
[OpenAPI specification of PARDOK](https://pardok.parlament-berlin.de/api/v1/openapi.json) with
[openapi-python-client](https://pypi.org/project/openapi-python-client/). **Do not edit it**, the changes would be lost. To generate it again run

```bash
uv run python scripts/generate_pardok_client.py
```

No API key is needed. The generator does not have to be installed, the script runs it with `uvx`. It downloads the current specification and replaces
the entire directory. Afterwards, look at the diff and run type check and tests:

```bash
uv run ty check
uv run pytest
```

Do this if PARDOK changes its API, or to use another endpoint. For the latter, first add its path to `ENDPOINTS` in
[generate_pardok_client.py](./scripts/generate_pardok_client.py), because only the endpoints listed there are generated.

The script takes care of some peculiarities:

- The version of the generator is pinned to 0.29.1. Newer ones generate code for `httpx2`, but pazufa-corelib still uses `httpx`.
- Properties called `D` are removed from the specification, because they crash the generated code. The value is still available as `item["D"]`.
- The endpoints get package names without umlauts.

Pagination, retries and error handling are not generated, see [api.py](./pazufa_scraper_be/pardok/api.py) and [http.py](./pazufa_scraper_be/http.py).

### Testing

Unit and integration tests are organized as

```text
tests
├── integration
└── unit
    └── pazufa_scraper_be
        ├── conftest.py & helpers.py
        └── {module/}test_{module}.py
```

To run unit tests use

```bash
pytest
pytest tests/unit
```

To get the test coverage run

```bash
pytest --cov
```

or

```bash
pytest --cov --cov-report=html
```

to create a `htmlcov/` directory with the results. Run

```bash
open htmlcov/index.html
```

for an interactive overview.

Note: Below is yet to be implemented.

To run integration tests use

```bash
pytest -m integration
```

Note: Integration tests are marked with `@pytest.mark.integration` and only executed when explicitly requested.
