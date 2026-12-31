import argparse
import os
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Annotated, Any, Self, get_type_hints
from urllib.parse import urlsplit

_ENV_PREFIX = "PAZUFA_"
_LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR")

# Hosts of the backend per environment. All others are unknown.
PRODUCTION_HOSTS = ["pazufa.de", "api.pazufa.de"]
STAGING_HOSTS = ["staging.pazufa.de", "staging.api.pazufa.de"]
DEVELOPMENT_HOSTS = ["localhost", "127.0.0.1", "host.docker.internal"]


class ConfigError(ValueError):
    """Raised if a setting is missing or invalid."""


def _parse_int(value: str) -> int:
    try:
        return int(value)

    except ValueError:
        msg = f"must be an integer, got '{value}'"
        raise ConfigError(msg) from None


def _parse_bool(value: str) -> bool:
    return value.lower() in ("1", "true")


def _parse_log_level(value: str) -> str:
    if value.upper() not in _LOG_LEVELS:
        msg = f"must be one of {', '.join(_LOG_LEVELS)}, got '{value}'"
        raise ConfigError(msg)

    return value.upper()


@dataclass(frozen=True, kw_only=True)
class _Setting:
    """Describes how a field of ``Config`` is set. Flag and environment variable are named like the field.

    Secrets have no flag, because it would end up in the shell history and the process list.
    """

    help: str
    parse: Callable[[str], Any] = str
    short_flag: str | None = None
    is_secret: bool = False
    has_env_var: bool = True


@dataclass(frozen=True, kw_only=True)
class Config:
    """Settings of a run. Each field is an environment variable and, except for secrets, a flag, e.g. ``PAZUFA_API_URL`` and ``--api-url``.

    Optional features are active if their token is set: submitting (``api_token``), LLM usage (``llm_token``) and shipping metrics
    and logs (``observability_username`` and ``observability_password``).
    """

    pardok_api_key: Annotated[str, _Setting(help="key for the PARDOK API, required", is_secret=True)]
    wahlperiode: Annotated[int, _Setting(help="Wahlperiode to process", parse=_parse_int, short_flag="-w")] = 20
    full: Annotated[
        bool,
        _Setting(help="process all Vorgänge, even if they did not change since they were accepted by the backend", parse=_parse_bool, has_env_var=False),
    ] = False
    log_level: Annotated[str, _Setting(help=f"log level for std err: {', '.join(_LOG_LEVELS)}", parse=_parse_log_level)] = "INFO"

    api_url: Annotated[str, _Setting(help="URL of the PaZuFa backend")] = "http://localhost:8080"
    api_token: Annotated[str | None, _Setting(help="token of the PaZuFa backend, activates submission", is_secret=True)] = None

    llm_token: Annotated[str | None, _Setting(help="token of the LLM provider, activates summaries and short titles", is_secret=True)] = None
    llm_model: Annotated[str, _Setting(help="LLM to use")] = "openrouter/mistralai/mistral-small-2603"
    llm_timeout: Annotated[int, _Setting(help="timeout for LLM calls in seconds", parse=_parse_int)] = 5 * 60

    prometheus_url: Annotated[str, _Setting(help="URL of the Pushgateway")] = "http://localhost:9091"
    loki_url: Annotated[str, _Setting(help="URL of Loki")] = "http://localhost:3100"
    # NOTE: Both are needed to push metrics and logs.
    observability_username: Annotated[str | None, _Setting(help="user of the Pushgateway and Loki", is_secret=True)] = None
    observability_password: Annotated[str | None, _Setting(help="password of this user, both activate pushing metrics and logs", is_secret=True)] = None

    debug: Annotated[bool, _Setting(help="save the payload of every Vorgang as JSON", parse=_parse_bool)] = False
    debug_include_volltext: Annotated[bool, _Setting(help="keep the Volltext in these JSON files", parse=_parse_bool)] = False

    cache_dir: Annotated[Path, _Setting(help="directory for PDFs, texts and LLM results", parse=Path)] = Path(".cache")
    debug_dir: Annotated[Path, _Setting(help="directory for the JSON files of the debug mode", parse=Path)] = Path(".debug")
    state_dir: Annotated[Path, _Setting(help="directory for what the backend accepted", parse=Path)] = Path(".cache") / "state"

    def __post_init__(self: Self) -> None:
        """Validate values that would otherwise fail late."""
        if self.llm_timeout <= 0:
            msg = f"{_describe(name='llm_timeout')} must be greater than 0."
            raise ConfigError(msg)

        if self.backend_host is None:
            msg = f"{_describe(name='api_url')} is not a valid URL: '{self.api_url}'"
            raise ConfigError(msg)

    @classmethod
    def load(cls, argv: Sequence[str] | None = None, env: Mapping[str, str] = os.environ) -> Self:
        """Read settings from flags and environment variables. A flag wins over the environment variable.

        An empty environment variable counts as not set. An empty flag resets a setting to its default.

        Args:
            argv: Arguments of the command line, by default those of the process.
            env: Environment variables.

        Raises:
            ConfigError: If a required setting is missing or a value is invalid.
        """
        flags = vars(_create_parser(cls=cls).parse_args(argv))
        values = {}
        for name, setting in _get_settings(cls=cls).items():
            value = flags.get(name)
            if value is None and setting.has_env_var:
                value = env.get(_get_env_var(name=name))

            if isinstance(value, bool):
                values[name] = value

            elif value:
                try:
                    values[name] = setting.parse(value)

                except ConfigError as error:
                    msg = f"{_describe(name=name)} {error}."
                    raise ConfigError(msg) from None

        if "pardok_api_key" not in values:
            msg = f"{_describe(name='pardok_api_key')} is not set. Find the public key at https://pardok.parlament-berlin.de/portala/opendata.tt.html"
            raise ConfigError(msg)

        return cls(**values)

    @property
    def backend_host(self: Self) -> str | None:
        """Host of the backend, without port."""
        return urlsplit(self.api_url).hostname

    @property
    def secrets(self: Self) -> list[str]:
        """All values that must not appear in logs."""
        values = (getattr(self, name) for name, setting in _get_settings(cls=type(self)).items() if setting.is_secret)
        return [value for value in values if value]

    @property
    def environment(self: Self) -> str:
        """Environment the run belongs to: production, staging, development or unknown.

        Development includes runs that do not submit anything. Unknown is any other backend host.
        """
        if self.api_token is None or self.backend_host in DEVELOPMENT_HOSTS:
            return "development"

        if self.backend_host in STAGING_HOSTS:
            return "staging"

        if self.backend_host in PRODUCTION_HOSTS:
            return "production"

        return "unknown"


def _get_settings(cls: type[Config]) -> dict[str, _Setting]:
    return {name: hint.__metadata__[0] for name, hint in get_type_hints(cls, include_extras=True).items()}


def _get_flag(name: str) -> str:
    return f"--{name.replace('_', '-')}"


def _get_env_var(name: str) -> str:
    return f"{_ENV_PREFIX}{name.upper()}"


def _describe(name: str) -> str:
    env_var = _get_env_var(name=name)
    return env_var if _get_settings(cls=Config)[name].is_secret else f"{env_var} ({_get_flag(name=name)})"


def _create_parser(cls: type[Config]) -> argparse.ArgumentParser:
    settings = _get_settings(cls=cls)
    secrets = [f"  {_get_env_var(name=name)}: {setting.help}" for name, setting in settings.items() if setting.is_secret]
    parser = argparse.ArgumentParser(
        prog="pazufa-scraper-be",
        description="Load all Gesetze of a Wahlperiode from PARDOK and submit new and changed ones to the PaZuFa API.",
        epilog="\n".join(["only as environment variable:", *secrets]),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    defaults = {field.name: field.default for field in fields(cls)}
    for name, setting in settings.items():
        if setting.is_secret:
            continue

        default = defaults[name]
        notes = [f"env: {_get_env_var(name=name)}"] if setting.has_env_var else []
        if not isinstance(default, bool):
            notes.append(f"default: {default}")

        help_text = f"{setting.help} [{', '.join(notes)}]" if notes else setting.help
        names = [*([setting.short_flag] if setting.short_flag else []), _get_flag(name=name)]
        if not isinstance(default, bool):
            parser.add_argument(*names, dest=name, metavar="VALUE", help=help_text)

        elif setting.has_env_var:
            # NOTE: Adds --no-<name> as well, to overrule the environment variable.
            parser.add_argument(*names, dest=name, action=argparse.BooleanOptionalAction, default=None, help=help_text)

        else:
            parser.add_argument(*names, dest=name, action="store_true", help=help_text)

    return parser
