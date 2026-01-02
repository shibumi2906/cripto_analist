"""Loguru logging configuration with structured logging and masking."""

import re
import sys
from contextvars import ContextVar
from pathlib import Path
from typing import Any, Dict

from loguru import logger

# Context variable for request ID
request_id_var: ContextVar[str] = ContextVar("request_id", default="unknown")


def get_request_id() -> str:
    """Get current request ID from context."""
    return request_id_var.get()


def set_request_id(request_id: str) -> None:
    """Set request ID in context."""
    request_id_var.set(request_id)


def mask_api_key(record: Dict[str, Any]) -> None:
    """Mask API keys in log records."""
    if "message" in record:
        message = str(record["message"])
        
        # Pattern for API keys (common formats)
        patterns = [
            r'(?i)(api[_-]?key["\']?\s*[:=]\s*["\']?)([a-zA-Z0-9_-]{20,})(["\']?)',
            r'(?i)(apikey["\']?\s*[:=]\s*["\']?)([a-zA-Z0-9_-]{20,})(["\']?)',
            r'(?i)(secret["\']?\s*[:=]\s*["\']?)([a-zA-Z0-9_-]{20,})(["\']?)',
            r'(?i)(token["\']?\s*[:=]\s*["\']?)([a-zA-Z0-9_-]{20,})(["\']?)',
        ]
        
        for pattern in patterns:
            message = re.sub(
                pattern,
                lambda m: f"{m.group(1)}***MASKED***{m.group(3) if len(m.groups()) > 2 else ''}",
                message
            )
        
        record["message"] = message


def setup_logging(log_dir: Path = Path("logs")) -> None:
    """
    Setup Loguru logging with multiple sinks.
    
    Args:
        log_dir: Directory for log files
    """
    # Remove default handler
    logger.remove()
    
    # Create logs directory
    log_dir.mkdir(exist_ok=True)
    
    # Format with request ID
    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<yellow>request_id={extra[request_id]}</yellow> | "
        "<level>{message}</level>"
    )
    
    # Console sink (INFO and above)
    logger.add(
        sys.stdout,
        format=log_format,
        level="INFO",
        colorize=True,
        filter=lambda record: record["level"].name in ["INFO", "WARNING", "ERROR", "CRITICAL"],
    )
    
    # General log file (all levels)
    logger.add(
        log_dir / "app.log",
        format=log_format,
        level="DEBUG",
        rotation="10 MB",
        retention="7 days",
        compression="zip",
        filter=lambda record: record["name"] != "httpx" and "api" not in record["name"].lower(),
    )
    
    # API log file (full request/response dumps)
    logger.add(
        log_dir / "api.log",
        format=log_format,
        level="DEBUG",
        rotation="10 MB",
        retention="7 days",
        compression="zip",
        filter=lambda record: "api" in record["name"].lower() or "httpx" in record["name"].lower(),
        enqueue=True,
    )
    
    # LLM log file (prompts and responses)
    logger.add(
        log_dir / "llm.log",
        format=log_format,
        level="DEBUG",
        rotation="10 MB",
        retention="7 days",
        compression="zip",
        filter=lambda record: "llm" in record["name"].lower() or "openai" in record["name"].lower(),
        enqueue=True,
    )
    
    # Audit log file (user actions)
    logger.add(
        log_dir / "audit.log",
        format=log_format,
        level="INFO",
        rotation="10 MB",
        retention="30 days",
        compression="zip",
        filter=lambda record: record.get("extra", {}).get("audit", False),
        enqueue=True,
    )
    
    # Configure logger to add request_id and mask API keys
    def add_request_id(record):
        """Add request_id to log record."""
        record["extra"]["request_id"] = get_request_id()
        mask_api_key(record)
    
    # Patch logger to add request_id and mask on each log
    logger = logger.patch(add_request_id)


def get_logger(name: str):
    """Get logger instance with name."""
    return logger.bind(name=name)

