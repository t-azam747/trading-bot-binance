"""
bot/logging_config.py
~~~~~~~~~~~~~~~~~~~~~
Configures structured logging for the trading bot.

Logs are written to:
  - bot.log  (file, always)
  - stdout   (console, INFO+ only)

Format: [TIMESTAMP] [LEVEL] [MODULE] message
"""

import logging
import os
import sys
from logging.handlers import RotatingFileHandler

LOG_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "bot.log")
LOG_FORMAT = "[%(asctime)s] [%(levelname)-8s] [%(name)s] %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_configured = False


def setup_logging(log_level: int = logging.DEBUG) -> None:
    """
    Set up root logger with rotating file handler and stream handler.

    This function is idempotent; calling it multiple times has no effect.

    Args:
        log_level: Minimum log level to capture (default: DEBUG).
    """
    global _configured
    if _configured:
        return

    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=DATE_FORMAT)

    # --- File handler (DEBUG+) ---
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,  # 5 MB
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # --- Console handler (INFO+) ---
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

    _configured = True

    logging.getLogger(__name__).info(
        "Logging initialised — file: %s", LOG_FILE
    )


def get_logger(name: str) -> logging.Logger:
    """
    Return a named logger, ensuring logging is configured first.

    Args:
        name: Logger name (typically ``__name__`` of the calling module).

    Returns:
        A configured :class:`logging.Logger` instance.
    """
    setup_logging()
    return logging.getLogger(name)
