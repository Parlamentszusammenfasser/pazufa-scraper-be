"""The answers come from a local server, so the way of the costs through litellm and the corelib is tested as well."""

import asyncio
import json
import logging
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

import litellm
import pytest
from pazufa_corelib.llm import KurztitelResult, LLMConnectorError

from pazufa_scraper_be.config import Config
from pazufa_scraper_be.llm import LLMConnector


class FakeOpenRouter:
    """Answers with the given arguments and costs, one after another."""

    def __init__(self) -> None:
        """Start without answers."""
        self.answers: list[tuple[dict[str, Any], float | None]] = []
        self.requests: list[dict[str, Any]] = []

    def answer(self, request: dict[str, Any]) -> dict[str, Any]:
        """Return the next answer in the format of OpenRouter."""
        self.requests.append(request)
        arguments, cost = self.answers.pop(0)
        function = {"name": request["tools"][0]["function"]["name"], "arguments": json.dumps(arguments)}
        message = {"role": "assistant", "content": None, "tool_calls": [{"id": "call", "type": "function", "function": function}]}
        usage = {"prompt_tokens": 1000, "completion_tokens": 100, "total_tokens": 1100} | ({} if cost is None else {"cost": cost})
        choices = [{"index": 0, "finish_reason": "tool_calls", "message": message}]
        return {"id": "gen", "object": "chat.completion", "created": 1, "model": request["model"], "choices": choices, "usage": usage}


@pytest.fixture
def openrouter(monkeypatch: pytest.MonkeyPatch) -> Iterator[FakeOpenRouter]:
    """Start a local server and use it instead of the real one."""
    fake = FakeOpenRouter()

    class _Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            content = json.dumps(fake.answer(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002, ANN401
            """Do not print the requests."""

    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("OPENROUTER_API_BASE", f"http://127.0.0.1:{server.server_port}")
    yield fake
    server.shutdown()
    server.server_close()


def _connector() -> LLMConnector:
    return LLMConnector(model=Config.llm_model, api_key="key", timeout_seconds=10)


KURZTITEL = {"kurztitel": "Bibliotheken"}


def test__costs_of_summaries_and_short_titles(openrouter: FakeOpenRouter) -> None:
    """Both are requested and summed up. An unused connector costs nothing."""
    connector = _connector()
    assert connector.total_cost_usd == 0

    async def _use() -> None:
        await connector.extract("Prompt", KurztitelResult)
        await connector.summarize_dokument(titel="Titel", text="Text")

    openrouter.answers = [(KURZTITEL, 0.25), ({"zusammenfassung": "Eine Zusammenfassung. " * 10}, 0.5)]
    asyncio.run(_use())

    assert connector.total_cost_usd == 0.75
    assert [request["usage"] for request in openrouter.requests] == [{"include": True}] * 2


def test__invalid_answers_cost_as_well(openrouter: FakeOpenRouter) -> None:
    """They are repeated, and finally fail."""
    connector = _connector()
    openrouter.answers = [({"wrong": 1}, 0.25)] * 20

    with pytest.raises(LLMConnectorError):
        asyncio.run(connector.extract("Prompt", KurztitelResult))

    assert len(openrouter.requests) > 1
    assert connector.total_cost_usd == 0.25 * len(openrouter.requests)


def test__incomplete_costs_are_unknown(openrouter: FakeOpenRouter, caplog: pytest.LogCaptureFixture) -> None:
    """A sum that is too low would be misleading. One warning per run is enough."""
    connector = _connector()

    async def _use() -> None:
        for _ in range(3):
            await connector.extract("Prompt", KurztitelResult)

    openrouter.answers = [(KURZTITEL, 0.25), (KURZTITEL, None), (KURZTITEL, None)]
    with caplog.at_level(logging.WARNING):
        asyncio.run(_use())

    assert connector.total_cost_usd is None
    (message,) = [record.getMessage() for record in caplog.records if record.name == "pazufa_scraper_be.llm"]
    assert Config.llm_model in message


def test__price_list_is_the_fallback(openrouter: FakeOpenRouter, monkeypatch: pytest.MonkeyPatch) -> None:
    """Used if the provider does not report the costs but litellm knows the model."""
    prices = {Config.llm_model: (0.001, 0.002)}

    def _cost_per_token(model: str, prompt_tokens: int, completion_tokens: int) -> tuple[float, float]:
        return prices[model][0] * prompt_tokens, prices[model][1] * completion_tokens

    monkeypatch.setattr(litellm, "cost_per_token", _cost_per_token)
    connector = _connector()
    openrouter.answers = [(KURZTITEL, None)]

    asyncio.run(connector.extract("Prompt", KurztitelResult))

    assert connector.total_cost_usd == pytest.approx(1.2)
