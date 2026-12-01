"""Centralized application logging configuration."""

import logging
import sys

from app.core.config import get_settings


def configure_logging() -> logging.Logger:
    """Configure root logger formatting and level from application settings."""
    settings = get_settings()
    level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)

    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True,
    )

    logger = logging.getLogger("arth")
    logger.setLevel(level)
    return logger
