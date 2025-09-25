"""Logging utilities for consistent formatting across the project."""

from __future__ import annotations

import logging
from pathlib import Path

from loguru import logger


def configure_logging(level: str = "INFO", log_dir: str | Path | None = None) -> None:
    """Initialize loguru and standard logging sinks."""
    logging.basicConfig(level=getattr(logging, level.upper(), logging.INFO))
    logger.remove()
    logger.add(
        lambda m: print(m, end=""),
        level=level.upper(),
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level}</level> | {message}",
    )
    if log_dir:
        log_dir = Path(log_dir)
        log_dir.mkdir(parents=True, exist_ok=True)
        logger.add(log_dir / "run.log", level=level.upper(), rotation="1 week")


__all__ = ["configure_logging", "logger"]
