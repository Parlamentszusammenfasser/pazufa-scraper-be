from dataclasses import fields
from pathlib import Path
from typing import Any

import pytest

from pazufa_scraper_be.config import Config, ConfigError

ENV = {"PAZUFA_PARDOK_API_KEY": "key"}
SECRETS = {"pardok_api_key", "api_token", "llm_token", "observability_username", "observability_password"}


def test__load__uses_defaults() -> None:
    """Only the key of PARDOK is required. Empty variables count as not set."""
    config = Config.load(argv=[], env=ENV | {"PAZUFA_API_TOKEN": "", "PAZUFA_API_URL": "", "PAZUFA_DEBUG": "0"})

    assert config == Config(pardok_api_key="key")
    assert config.api_token is None
    assert (config.wahlperiode, config.backend_host) == (20, "localhost")


def test__load__reads_variables() -> None:
    """Values are converted to the right type."""
    env = ENV | {"PAZUFA_API_TOKEN": "token", "PAZUFA_API_URL": "https://api.pazufa.de/x", "PAZUFA_LLM_TIMEOUT": "10", "PAZUFA_DEBUG": "True"}
    env |= {"PAZUFA_WAHLPERIODE": "19", "PAZUFA_LOG_LEVEL": "debug"}

    config = Config.load(argv=[], env=env)

    assert (config.api_token, config.backend_host, config.llm_timeout) == ("token", "api.pazufa.de", 10)
    assert (config.debug, config.wahlperiode, config.log_level) == (True, 19, "DEBUG")


def test__load__reads_observability_settings() -> None:
    """Only the URLs have defaults."""
    config = Config.load(argv=[], env=ENV | {"PAZUFA_OBSERVABILITY_PASSWORD": "secret"})
    assert (config.prometheus_url, config.observability_username, config.observability_password) == ("http://localhost:9091", None, "secret")

    config = Config.load(argv=[], env=ENV | {"PAZUFA_PROMETHEUS_URL": "https://prom.pazufa.de/", "PAZUFA_OBSERVABILITY_USERNAME": "me"})
    assert (config.prometheus_url, config.observability_username, config.observability_password) == ("https://prom.pazufa.de/", "me", None)

    assert Config.load(argv=[], env=ENV).loki_url == "http://localhost:3100"
    assert Config.load(argv=[], env=ENV | {"PAZUFA_LOKI_URL": "https://loki.pazufa.de/"}).loki_url == "https://loki.pazufa.de/"


@pytest.mark.parametrize(
    ("api_url", "api_token", "expected"),
    [
        ("https://pazufa.de", "token", "production"),
        ("https://PaZuFa.de:443/", "token", "production"),
        ("https://staging.pazufa.de", "token", "staging"),
        ("https://api.pazufa.de", "token", "production"),
        ("https://staging.api.pazufa.de", "token", "staging"),
        ("https://wiki.pazufa.de", "token", "unknown"),
        ("https://example.com", "token", "unknown"),
        ("http://localhost:8080", "token", "development"),
        ("http://127.0.0.1:8080", "token", "development"),
        ("http://host.docker.internal:8080", "token", "development"),
        ("https://pazufa.de", None, "development"),
    ],
)
def test__environment(api_url: str, api_token: str | None, expected: str) -> None:
    """Only a run that submits to a hosted backend counts for it."""
    assert Config(pardok_api_key="key", api_url=api_url, api_token=api_token).environment == expected


@pytest.mark.parametrize(
    ("env", "match"),
    [
        ({}, "PAZUFA_PARDOK_API_KEY"),
        (ENV | {"PAZUFA_LLM_TIMEOUT": "5m"}, "PAZUFA_LLM_TIMEOUT"),
        (ENV | {"PAZUFA_LLM_TIMEOUT": "0"}, "PAZUFA_LLM_TIMEOUT"),
        (ENV | {"PAZUFA_API_URL": "localhost"}, "PAZUFA_API_URL"),
        (ENV | {"PAZUFA_WAHLPERIODE": "XX"}, "PAZUFA_WAHLPERIODE"),
        (ENV | {"PAZUFA_LOG_LEVEL": "LOUD"}, "PAZUFA_LOG_LEVEL"),
    ],
)
def test__load__reports_invalid_values(env: dict[str, str], match: str) -> None:
    """Mistakes are reported before anything is processed."""
    with pytest.raises(ConfigError, match=match):
        Config.load(argv=[], env=env)


def test__load__every_setting_but_secrets_has_a_flag() -> None:
    """A flag is named like the field and wins over the environment variable."""
    expected: dict[str, Any] = {
        "wahlperiode": 18,
        "full": True,
        "log_level": "ERROR",
        "api_url": "https://staging.pazufa.de",
        "llm_model": "model",
        "llm_timeout": 7,
        "prometheus_url": "http://prom",
        "loki_url": "http://loki",
        "debug": True,
        "debug_include_volltext": True,
        "cache_dir": Path("cache"),
        "debug_dir": Path("debug"),
        "state_dir": Path("state"),
    }
    assert set(expected) == {field.name for field in fields(Config)} - SECRETS

    argv = []
    for name, value in expected.items():
        flag = f"--{name.replace('_', '-')}"
        argv += [flag] if value is True else [flag, str(value)]

    env = ENV | {f"PAZUFA_{name.upper()}": "0" for name in expected}
    assert Config.load(argv=argv, env=env) == Config(pardok_api_key="key", **expected)


@pytest.mark.parametrize("name", sorted(SECRETS))
def test__load__secrets_have_no_flag(name: str) -> None:
    """They would end up in the shell history and the process list."""
    with pytest.raises(SystemExit):
        Config.load(argv=[f"--{name.replace('_', '-')}", "value"], env=ENV)

    assert getattr(Config.load(argv=[], env=ENV | {f"PAZUFA_{name.upper()}": "value"}), name) == "value"


def test__load__flag_switches_off_what_the_environment_activates() -> None:
    """Otherwise, the variable would have to be unset for a single run."""
    assert not Config.load(argv=["--no-debug"], env=ENV | {"PAZUFA_DEBUG": "1"}).debug
    assert Config.load(argv=["--api-url", ""], env=ENV | {"PAZUFA_API_URL": "https://pazufa.de"}).api_url == Config.api_url


def test__load__full_is_only_a_flag() -> None:
    """A forgotten variable would process everything in every run."""
    assert not Config.load(argv=[], env=ENV | {"PAZUFA_FULL": "1"}).full
    assert Config.load(argv=["--full"], env=ENV).full


def test__load__help_names_variables_but_no_values(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    """The help must not reveal secrets of the environment."""
    monkeypatch.setenv("COLUMNS", "300")
    with pytest.raises(SystemExit):
        Config.load(argv=["--help"], env=ENV | {"PAZUFA_API_TOKEN": "my-secret"})

    output = capsys.readouterr().out
    assert "PAZUFA_API_TOKEN" in output
    assert "PAZUFA_FULL" not in output
    assert "my-secret" not in output


def test__secrets() -> None:
    """Only values that are set."""
    assert Config(pardok_api_key="key", api_token="api", observability_password="secret").secrets == ["key", "api", "secret"]  # noqa: S106
