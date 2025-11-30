"""
Logging configuration using loguru.
Provides structured logging for the application.
"""

import sys
from pathlib import Path
from loguru import logger
from config.settings import get_settings


def setup_logging():
    """
    Configure application logging with loguru.
    Sets up console and file handlers with appropriate formatting.
    """
    settings = get_settings()

    # Remove default handler
    logger.remove()

    # Console logging with colors
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=settings.log_level,
        colorize=True,
        backtrace=True,
        diagnose=True
    )

    # Ensure logs directory exists
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    # File logging (daily rotation)
    logger.add(
        "logs/app_{time:YYYY-MM-DD}.log",
        rotation="00:00",  # Rotate at midnight
        retention="30 days",  # Keep logs for 30 days
        level=settings.log_level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        backtrace=True,
        diagnose=True,
        enqueue=True  # Thread-safe logging
    )

    # Error-only log file
    logger.add(
        "logs/errors_{time:YYYY-MM-DD}.log",
        rotation="00:00",
        retention="90 days",  # Keep error logs longer
        level="ERROR",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        backtrace=True,
        diagnose=True,
        enqueue=True
    )

    logger.info(f"Logging configured with level: {settings.log_level}")
    logger.info(f"Environment: {settings.environment}")

    return logger


# Initialize logging on module import
setup_logging()
