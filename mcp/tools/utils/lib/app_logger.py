import logging
import os
from datetime import datetime


def setup_logger(
    log_dir="logs", log_file="app.log", level=logging.INFO, name="intelligent_assist"
):
    """
    Sets up a custom logger for the application.

    Args:
        log_dir (str): Directory where log files will be stored.
        log_file (str): Name of the log file.
        level (int): Logging level (e.g., logging.INFO, logging.DEBUG, logging.ERROR).
        name (str): Name of the logger instance.

    Returns:
        logging.Logger: Configured logger instance.
    """
    # Ensure the log directory exists
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    log_filepath = os.path.join(log_dir, log_file)

    # Get the logger instance
    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.propagate = False  # Prevent messages from being passed to the root logger

    # Remove existing handlers to prevent duplicate logs if called multiple times
    if logger.handlers:
        for handler in logger.handlers:
            logger.removeHandler(handler)

    # Console Handler (for displaying logs in the terminal)
    console_handler = logging.StreamHandler()
    console_formatter = logging.Formatter("%(levelname)s: %(message)s")
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # File Handler (for saving logs to a file)
    file_handler = logging.FileHandler(log_filepath, encoding="utf-8")
    # Add timestamp to file logs
    file_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    return logger


# Initialize the logger for your project
# You can adjust the log file name, directory, and level as needed
logger = setup_logger(
    log_dir="logs",
    log_file="ingestion.log",
    level=logging.INFO,
    name="ingestion_logger",
)
