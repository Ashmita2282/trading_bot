"""
Centralized logging configuration for the trading bot.

All API requests, responses, and errors are written to `trading_bot.log`
in addition to the console, so every session leaves an auditable trail.
"""
import logging
import sys
from pathlib import Path

LOG_FILE = Path(__file__).resolve().parent.parent / "trading_bot.log"


def get_logger(name: str = "trading_bot") -> logging.Logger:
    """Return a configured logger (idempotent - safe to call many times)."""
    logger = logging.getLogger(name)

    if logger.handlers:  # already configured
        return logger

    logger.setLevel(logging.DEBUG)

    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(fmt)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(fmt)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger
