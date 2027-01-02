import asyncio
import json
import logging
import sys
from collections.abc import Sequence

from pazufa_scraper_be.config import Config, ConfigError
from pazufa_scraper_be.loki import ship_logs
from pazufa_scraper_be.pardok import PardokApiError
from pazufa_scraper_be.run import run

logger = logging.getLogger("pazufa_scraper_be")

# NOTE: EX_UNAVAILABLE of sysexits.h. ``os`` does not have it on every platform.
EXIT_CODE_PARDOK_API_FAILED = 69


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point of the command line interface. Returns the exit code."""
    try:
        config = Config.load(argv=argv)

    except ConfigError as error:
        _configure_logging(level=logging.INFO)
        logger.error(error)  # noqa: TRY400
        return 1

    _configure_logging(level=logging.getLevelNamesMapping()[config.log_level])

    with ship_logs(config=config):
        return _run(config=config)


def _configure_logging(level: int) -> None:
    # NOTE: DEBUG is only for our own package. Other libraries would hide our lines, and we do not know what they log.
    handler = logging.StreamHandler()
    # NOTE: Our loggers create debug logs for Loki, even if they are not requested here.
    handler.addFilter(lambda record: record.levelno >= level or record.name.partition(".")[0] != logger.name)
    logging.basicConfig(level=max(level, logging.INFO), format="%(asctime)s [%(name)s] %(levelname)s: %(message)s", handlers=[handler])
    logger.setLevel(level)

    # NOTE: They log every request.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)


def _run(config: Config) -> int:
    try:
        stats = asyncio.run(run(config=config))

    except PardokApiError as error:
        msg = f"Nothing was processed, the next run tries again. {error}"
        logger.error(msg)  # noqa: TRY400
        return EXIT_CODE_PARDOK_API_FAILED

    except Exception as error:
        # NOTE: Has to be logged here, otherwise it is not shipped.
        msg = f"Run was aborted: {error}"
        logger.exception(msg)
        return 1

    msg = f"Finished:\n{json.dumps(stats.as_dict(), indent=2)}"
    logger.info(msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
