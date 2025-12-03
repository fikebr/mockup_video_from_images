"""Logging configuration for file and console output."""

import logging
import sys
from pathlib import Path


def setup_logging(log_file: Path | None = None) -> logging.Logger:
    """Configure logging to both file and console."""
    if log_file is None:
        log_file = Path("mockup_video.log")
    
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    logger = logging.getLogger("mockup_video")
    logger.setLevel(logging.DEBUG)
    
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

