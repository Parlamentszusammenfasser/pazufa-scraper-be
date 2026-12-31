---
status: accepted
date: 2026-12-22
---

# Generate the client for the PARDOK API

## Context and Problem Statement

PARDOK publishes an [OpenAPI specification](https://pardok.parlament-berlin.de/api/v1/openapi.json). The API is still marked as beta, so changes are
likely. Do we write the client by hand or generate it?

## Considered Options

* Generate it with [openapi-python-client](https://pypi.org/project/openapi-python-client/)
* Write it by hand

## Decision Outcome

Chosen option: "Generate it", because a change of the API becomes visible as a diff, and pazufa-corelib uses the same kind of client for the backend.
Both variants delivered identical data for WP 19 and WP 20.

`scripts/generate_pardok_client.py` generates only the endpoints we use. The rest of the package does not depend on the generated classes, but on
our own data model (`pardok/models.py`).

### Consequences

* Good, because request and response types do not have to be maintained.
* Bad, because the generated code is part of the repository and must not be edited.
* Bad, because pagination, retries and error handling are not generated and remain our own code.
* Bad, because the script has to work around a bug of the generator: properties called `D` crash the generated code.
* Neutral, because we are bound to version 0.29.1 of the generator until pazufa-corelib switches from `httpx` to `httpx2`.
