import json
import logging
import sys
from contextvars import ContextVar
from typing import Optional

from loguru import logger

# Context variables
correlation_id_var: ContextVar[str] = ContextVar("correlation_id", default="")
user_id_var: ContextVar[str] = ContextVar("user_id", default="")


def json_formatter(record) -> str:
    """Format log entry as JSON for production."""

    log_entry = {
        "timestamp": record["time"].isoformat(),
        "level": record["level"].name,
        "message": record["message"],
        "service": "quest-api",
        "module": record["name"],
        "function": record["function"],
        "line": record["line"],
    }

    # Add context vars
    log_entry["correlation_id"] = correlation_id_var.get("")
    log_entry["user_id"] = user_id_var.get("")

    # Add extra fields (structured kwargs)
    for key, value in record["extra"].items():
        log_entry[key] = value

    # Add exception if present
    if record["exception"]:
        import traceback as tb
        log_entry["exception"] = {
            "type": record["exception"].type.__name__,
            "value": str(record["exception"].value),
            "traceback": "".join(tb.format_tb(record["exception"].traceback))
        }

    return json.dumps(log_entry) + "\n"


def setup_logging(level: str = "INFO", environment: str = "development"):
    """Configure Loguru for FastAPI.

    Development: pretty colorized console output
    Production: structured JSON output + file rotation
    """
    # Remove default handler
    logger.remove()

    if environment == "development":
        # Pretty console output for development
        logger.add(
            sys.stdout,
            colorize=True,
            format=(
                "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
                "<level>{level: <8}</level> | "
                "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
                "<level>{message}</level>"
            ),
            level="DEBUG"
        )
    else:
        # JSON structured for production
        logger.add(
            sys.stdout,
            format=json_formatter,
            level=level
        )

        logger.add(
            "logs/app.json",
            format=json_formatter,
            rotation="500 MB",
            retention="10 days",
            compression="zip",
            level=level
        )

    logger.info("Logging configured", level=level, environment=environment)


def setup_sentry(dsn: Optional[str] = None, environment: str = "production"):
    """Configure Sentry error tracking."""
    if not dsn:
        logger.info("Sentry DSN not configured, skipping Sentry setup")
        return

    try:
        import sentry_sdk
        from sentry_sdk.integrations.logging import LoggingIntegration

        sentry_sdk.init(
            dsn=dsn,
            environment=environment,
            traces_sample_rate=0.1,
            integrations=[
                LoggingIntegration(
                    level=logging.INFO,
                    event_level=logging.ERROR
                )
            ]
        )
        logger.info("Sentry configured", environment=environment)
    except ImportError:
        logger.warning("sentry-sdk not installed, skipping Sentry setup")
