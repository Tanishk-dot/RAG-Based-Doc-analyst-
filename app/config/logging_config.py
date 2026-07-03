"""Logging configuration for the RAG application"""

import logging
import logging.config
import logging.handlers
from pathlib import Path
from datetime import datetime
from typing import Optional
import sys


# Log format definitions
DETAILED_FORMAT = (
    "%(asctime)s - %(name)s - %(levelname)s - "
    "[%(filename)s:%(lineno)d] - %(funcName)s() - %(message)s"
)

SIMPLE_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

CONSOLE_FORMAT = "%(levelname)s - %(name)s - %(message)s"


class RotatingFileHandler(logging.handlers.RotatingFileHandler):
    """Custom rotating file handler with date-based rotation"""

    pass


def setup_logging(
    log_level: str = "INFO",
    log_dir: str = "./logs",
    console_output: bool = True,
) -> logging.Logger:
    """
    Configure logging for the application

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_dir: Directory for log files
        console_output: Whether to output to console

    Returns:
        Configured logger instance
    """
    # Create log directory
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    # Parse log level
    try:
        level = getattr(logging, log_level.upper())
    except AttributeError:
        level = logging.INFO

    # Create logger configuration
    config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "detailed": {"format": DETAILED_FORMAT},
            "simple": {"format": SIMPLE_FORMAT},
            "console": {"format": CONSOLE_FORMAT},
        },
        "handlers": {
            "file": {
                "class": "logging.handlers.RotatingFileHandler",
                "level": level,
                "formatter": "detailed",
                "filename": log_path / "app.log",
                "maxBytes": 10485760,  # 10MB
                "backupCount": 5,
            },
            "error_file": {
                "class": "logging.handlers.RotatingFileHandler",
                "level": logging.ERROR,
                "formatter": "detailed",
                "filename": log_path / "error.log",
                "maxBytes": 10485760,  # 10MB
                "backupCount": 5,
            },
        },
        "loggers": {
            "app": {
                "level": level,
                "handlers": ["file", "error_file"],
                "propagate": False,
            },
            "uvicorn": {
                "level": level,
                "handlers": ["file"],
                "propagate": False,
            },
            "chromadb": {
                "level": logging.WARNING,
                "handlers": ["file"],
                "propagate": False,
            },
        },
        "root": {
            "level": level,
            "handlers": ["file", "error_file"],
        },
    }

    # Add console handler if requested
    if console_output:
        config["handlers"]["console"] = {
            "class": "logging.StreamHandler",
            "level": level,
            "formatter": "console",
            "stream": "ext://sys.stdout",
        }
        config["loggers"]["app"]["handlers"].append("console")
        config["root"]["handlers"].append("console")

    # Apply configuration
    logging.config.dictConfig(config)

    # Get root logger
    logger = logging.getLogger("app")
    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for a module

    Args:
        name: Logger name (typically __name__)

    Returns:
        Logger instance
    """
    return logging.getLogger(name)


class LoggerMixin:
    """Mixin to add logging to classes"""

    @property
    def logger(self) -> logging.Logger:
        """Get logger for this class"""
        return get_logger(self.__class__.__module__)


def configure_exception_logging() -> None:
    """Configure logging for uncaught exceptions"""

    def exception_handler(exc_type, exc_value, exc_traceback):
        """Log uncaught exceptions"""
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return

        logger = get_logger("app")
        logger.critical(
            "Uncaught exception",
            exc_info=(exc_type, exc_value, exc_traceback),
        )

    sys.excepthook = exception_handler
