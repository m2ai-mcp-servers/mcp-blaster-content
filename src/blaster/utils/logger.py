"""Structured logging for blaster.

Provides JSON-formatted logging with context support.
"""

import json
import logging
import sys
from datetime import datetime, timezone
from typing import Any, Optional


class JsonFormatter(logging.Formatter):
    """JSON log formatter for structured logging."""

    def __init__(self, service_name: str):
        super().__init__()
        self.service_name = service_name

    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON.

        Args:
            record: Log record to format

        Returns:
            JSON-formatted log string
        """
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "service": self.service_name,
        }

        if hasattr(record, "tool"):
            log_data["tool"] = record.tool
        if hasattr(record, "arguments"):
            log_data["arguments"] = record.arguments
        if hasattr(record, "error_code"):
            log_data["error_code"] = record.error_code
        if hasattr(record, "retryable"):
            log_data["retryable"] = record.retryable
        if hasattr(record, "result_type"):
            log_data["result_type"] = record.result_type

        for key, value in record.__dict__.items():
            if key not in (
                "name", "msg", "args", "created", "filename", "funcName",
                "levelname", "levelno", "lineno", "module", "msecs",
                "pathname", "process", "processName", "relativeCreated",
                "stack_info", "exc_info", "exc_text", "thread", "threadName",
                "message", "tool", "arguments", "error_code", "retryable",
                "result_type", "taskName",
            ):
                if not key.startswith("_"):
                    log_data[key] = value

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data)


class ContextLogger(logging.LoggerAdapter):
    """Logger adapter that adds context to all log messages."""

    def __init__(self, logger: logging.Logger, context: Optional[dict[str, Any]] = None):
        super().__init__(logger, context or {})

    def process(self, msg: str, kwargs: dict[str, Any]) -> tuple[str, dict[str, Any]]:
        """Add context to log message.

        Args:
            msg: Log message
            kwargs: Keyword arguments

        Returns:
            Processed message and kwargs
        """
        extra = kwargs.get("extra", {})
        extra.update(self.extra)
        kwargs["extra"] = extra
        return msg, kwargs

    def with_context(self, **kwargs: Any) -> "ContextLogger":
        """Create new logger with additional context.

        Args:
            **kwargs: Context key-value pairs

        Returns:
            New ContextLogger with merged context
        """
        new_context = {**self.extra, **kwargs}
        return ContextLogger(self.logger, new_context)


def setup_logger(
    name: str,
    level: int = logging.INFO,
    use_json: bool = True,
) -> ContextLogger:
    """Set up structured logger.

    Args:
        name: Logger name (usually service name)
        level: Logging level
        use_json: Whether to use JSON formatting

    Returns:
        Configured ContextLogger
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    logger.handlers.clear()

    handler = logging.StreamHandler(sys.stderr)
    handler.setLevel(level)

    if use_json:
        formatter = JsonFormatter(service_name=name)
    else:
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )

    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.propagate = False

    return ContextLogger(logger)


logger = setup_logger("blaster")
