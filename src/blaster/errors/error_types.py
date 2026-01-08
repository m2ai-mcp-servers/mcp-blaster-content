"""Error types for blaster.

Provides structured error handling with MCP-compatible error codes.
"""

from enum import Enum
from typing import Any, Optional
from dataclasses import dataclass, field
from datetime import datetime


class McpErrorCode(str, Enum):
    """MCP error codes for structured error handling."""

    VALIDATION_ERROR = "VALIDATION_ERROR"
    API_ERROR = "API_ERROR"
    NOT_FOUND = "NOT_FOUND"
    RATE_LIMIT = "RATE_LIMIT"
    AUTH_ERROR = "AUTH_ERROR"
    TIMEOUT_ERROR = "TIMEOUT_ERROR"
    CONFIG_ERROR = "CONFIG_ERROR"
    INTERNAL_ERROR = "INTERNAL_ERROR"
    INVALID_PARAMS = "INVALID_PARAMS"
    REQUEST_FAILED = "REQUEST_FAILED"
    CONTENT_ERROR = "CONTENT_ERROR"


@dataclass
class McpError(Exception):
    """Base MCP error with structured details.

    Attributes:
        code: Error code from McpErrorCode enum
        message: Human-readable error message
        cause: Original exception that caused this error
        context: Additional context data
        retryable: Whether the operation can be retried
        retry_after_ms: Suggested retry delay in milliseconds
        timestamp: When the error occurred
    """

    code: McpErrorCode
    message: str
    cause: Optional[Exception] = None
    context: dict[str, Any] = field(default_factory=dict)
    retryable: bool = False
    retry_after_ms: Optional[int] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def __post_init__(self):
        super().__init__(self.message)
        if self.cause:
            self.__cause__ = self.cause

    def __str__(self) -> str:
        return f"[{self.code.value}] {self.message}"

    def to_dict(self) -> dict[str, Any]:
        """Convert error to dictionary for JSON serialization."""
        return {
            "code": self.code.value,
            "message": self.message,
            "context": self.context,
            "retryable": self.retryable,
            "retry_after_ms": self.retry_after_ms,
            "timestamp": self.timestamp,
        }


class ValidationError(McpError):
    """Error for input validation failures."""

    def __init__(
        self,
        message: str,
        *,
        field: Optional[str] = None,
        value: Any = None,
        errors: Optional[list[dict]] = None,
    ):
        context = {}
        if field:
            context["field"] = field
        if value is not None:
            context["value"] = str(value)[:100]
        if errors:
            context["errors"] = errors

        super().__init__(
            code=McpErrorCode.VALIDATION_ERROR,
            message=message,
            context=context,
            retryable=False,
        )


class ContentError(McpError):
    """Error for content processing failures."""

    def __init__(
        self,
        message: str,
        *,
        content_type: Optional[str] = None,
        section: Optional[str] = None,
    ):
        context = {}
        if content_type:
            context["content_type"] = content_type
        if section:
            context["section"] = section

        super().__init__(
            code=McpErrorCode.CONTENT_ERROR,
            message=message,
            context=context,
            retryable=False,
        )


class ApiError(McpError):
    """Error for API/HTTP request failures."""

    def __init__(
        self,
        message: str,
        *,
        status_code: Optional[int] = None,
        endpoint: Optional[str] = None,
        response_body: Optional[str] = None,
    ):
        context = {}
        if status_code:
            context["status_code"] = status_code
        if endpoint:
            context["endpoint"] = endpoint
        if response_body:
            context["response_body"] = response_body[:500]

        retryable = status_code in (429, 500, 502, 503, 504) if status_code else False

        super().__init__(
            code=McpErrorCode.API_ERROR,
            message=message,
            context=context,
            retryable=retryable,
        )


class NotFoundError(McpError):
    """Error for resource not found."""

    def __init__(
        self,
        message: str,
        *,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
    ):
        context = {}
        if resource_type:
            context["resource_type"] = resource_type
        if resource_id:
            context["resource_id"] = resource_id

        super().__init__(
            code=McpErrorCode.NOT_FOUND,
            message=message,
            context=context,
            retryable=False,
        )


class RateLimitError(McpError):
    """Error for rate limit exceeded."""

    def __init__(
        self,
        message: str = "Rate limit exceeded",
        *,
        retry_after_ms: Optional[int] = None,
        limit: Optional[int] = None,
        remaining: Optional[int] = None,
    ):
        context = {}
        if limit:
            context["limit"] = limit
        if remaining is not None:
            context["remaining"] = remaining

        super().__init__(
            code=McpErrorCode.RATE_LIMIT,
            message=message,
            context=context,
            retryable=True,
            retry_after_ms=retry_after_ms or 60000,
        )


class ConfigError(McpError):
    """Error for configuration issues."""

    def __init__(
        self,
        message: str,
        *,
        config_key: Optional[str] = None,
        expected_type: Optional[str] = None,
    ):
        context = {}
        if config_key:
            context["config_key"] = config_key
        if expected_type:
            context["expected_type"] = expected_type

        super().__init__(
            code=McpErrorCode.CONFIG_ERROR,
            message=message,
            context=context,
            retryable=False,
        )


def is_mcp_error(error: Exception) -> bool:
    """Check if an exception is an McpError."""
    return isinstance(error, McpError)


def is_retryable_error(error: Exception) -> bool:
    """Check if an error is retryable."""
    if isinstance(error, McpError):
        return error.retryable
    return False
