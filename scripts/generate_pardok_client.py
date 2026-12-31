"""Generate ``pazufa_scraper_be/pardok/api_client`` from the OpenAPI specification of PARDOK.

Usage: ``uv run python scripts/generate_pardok_client.py``
"""

import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import httpx

SPEC_URL = "https://pardok.parlament-berlin.de/api/v1/openapi.json"
TARGET_DIR = Path(__file__).parents[1] / "pazufa_scraper_be" / "pardok" / "api_client"

# NOTE: Newer versions generate code for httpx2, but pazufa-corelib still uses httpx.
GENERATOR = "openapi-python-client@0.29.1"

# The endpoints we use and the name of their package. The original tags contain umlauts, which would end up in the module names.
ENDPOINTS = {"/vorgang": "vorgang", "/plenarprotokoll": "plenarprotokoll"}


def select_endpoints(spec: dict) -> dict:
    """Reduce the specification to the endpoints we use and the schemas they need."""
    paths = {path: spec["paths"][path] for path in ENDPOINTS}
    for path, tag in ENDPOINTS.items():
        paths[path]["get"]["tags"] = [tag]

    schemas = _drop_properties_named_d(spec["components"]["schemas"])
    used: dict[str, dict] = {}
    pending = _find_references(paths)
    while pending:
        name = pending.pop()
        used[name] = schemas[name]
        pending |= _find_references(schemas[name]) - used.keys()

    return {**spec, "paths": paths, "components": {**spec["components"], "schemas": {name: schemas[name] for name in schemas if name in used}}}


def _drop_properties_named_d(node: Any) -> Any:  # noqa: ANN401
    """Work around a bug of the generator: a property called ``d`` or ``D`` overwrites a variable of the generated code, which then crashes.

    Properties missing in the specification are still available with ``item["D"]``.
    """
    if isinstance(node, dict):
        cleaned = {key: _drop_properties_named_d(value) for key, value in node.items()}
        if isinstance(properties := cleaned.get("properties"), dict):
            cleaned["properties"] = {key: value for key, value in properties.items() if key.lower() != "d"}

        return cleaned

    if isinstance(node, list):
        return [_drop_properties_named_d(value) for value in node]

    return node


def _find_references(node: object) -> set[str]:
    if isinstance(node, dict):
        own = {node["$ref"].rpartition("/")[-1]} if isinstance(node.get("$ref"), str) else set()
        return own.union(*(_find_references(value) for value in node.values()))

    if isinstance(node, list):
        return set().union(*(_find_references(value) for value in node))

    return set()


def main() -> None:
    """Download the specification and replace the generated client."""
    spec = select_endpoints(httpx.get(SPEC_URL, timeout=60).raise_for_status().json())

    # NOTE: Generating outside of the project prevents that our ruff config is applied to the generated code.
    with tempfile.TemporaryDirectory() as tmp_dir:
        spec_file = Path(tmp_dir) / "openapi.json"
        spec_file.write_text(json.dumps(spec), encoding="utf-8")
        output_dir = Path(tmp_dir) / "api_client"
        command = ["uvx", GENERATOR, "generate", "--path", str(spec_file), "--output-path", str(output_dir), "--meta", "none", "--fail-on-warning"]
        subprocess.run(command, check=True, cwd=tmp_dir)  # noqa: S603

        shutil.rmtree(TARGET_DIR, ignore_errors=True)
        shutil.copytree(output_dir, TARGET_DIR, ignore=shutil.ignore_patterns(".ruff_cache", "__pycache__"))


if __name__ == "__main__":
    main()
