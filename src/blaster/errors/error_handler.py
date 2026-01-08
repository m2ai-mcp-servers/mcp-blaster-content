"""Error handler for blaster.

Provides centralized error handling with MCP-compatible responses.
"""

import logging
import traceback
from typing import Any, Callable, Optional

from mcp.types import TextContent
from pydantic import ValidationError as PydanticValidationError

from .error_types import (
    McpError,
    McpErrorCode,
    ValidationError,
    ContentError,
    is_mcp_error,
)

logger = logging.getLogger("blaster")


def handle_mcp_error(
    error: Exception,
    *,
    tool_name: Optional[str] = None,
    include_stack_trace: bool = False,
) -> list[TextContent]:
    """Convert any exception to MCP TextContent error response.

    Args:
        error: The exception to handle
        tool_name: Name of the tool that raised the error (for logging)
        include_stack_trace: Whether to include stack trace in response

    Returns:
        List containing a single TextContent with error details
    """
    mcp_error = _convert_to_mcp_error(error)

    log_extra = {
        "error_code": mcp_error.code.value,
        "retryable": mcp_error.retryable,
    }
    if tool_name:
        log_extra["tool"] = tool_name

    if mcp_error.code in (McpErrorCode.INTERNAL_ERROR, McpErrorCode.API_ERROR):
        logger.error(
            f"Error in {tool_name or 'unknown'}: {mcp_error}",
            extra=log_extra,
            exc_info=error
        )
    else:
        logger.warning(
            f"Error in {tool_name or 'unknown'}: {mcp_error}",
            extra=log_extra
        )

    error_text = _format_error_response(mcp_error, include_stack_trace)
    return [TextContent(type="text", text=error_text)]


def _convert_to_mcp_error(error: Exception) -> McpError:
    """Convert any exception to an McpError.

    Args:
        error: The exception to convert

    Returns:
        McpError instance
    """
    if is_mcp_error(error):
        return error

    if isinstance(error, PydanticValidationError):
        return ValidationError(
            message=f"Validation error: {error.error_count()} validation error(s)",
            errors=[
                {
                    "field": ".".join(str(loc) for loc in e["loc"]),
                    "message": e["msg"],
                    "type": e["type"],
                }
                for e in error.errors()
            ],
        )

    if isinstance(error, ValueError):
        return ValidationError(message=str(error))

    if isinstance(error, KeyError):
        return ValidationError(
            message=f"Missing required field: {str(error)}",
            field=str(error).strip("'\""),
        )

    return McpError(
        code=McpErrorCode.INTERNAL_ERROR,
        message=f"Unexpected error: {str(error)}",
        cause=error,
        retryable=False,
    )


def _format_error_response(error: McpError, include_stack_trace: bool = False) -> str:
    """Format an McpError as a user-friendly string.

    Args:
        error: The error to format
        include_stack_trace: Whether to include stack trace

    Returns:
        Formatted error string
    """
    lines = [
        f"Error: {error.message}",
        f"Code: {error.code.value}",
    ]

    if error.retryable:
        lines.append("Status: Retryable")
        if error.retry_after_ms:
            lines.append(f"Retry after: {error.retry_after_ms}ms")

    if error.context:
        lines.append("Details:")
        for key, value in error.context.items():
            lines.append(f"  {key}: {value}")

    if include_stack_trace and error.cause:
        lines.append("")
        lines.append("Stack trace:")
        lines.append(
            traceback.format_exception_only(type(error.cause), error.cause)[-1].strip()
        )

    return "\n".join(lines)


async def with_error_handling(
    func: Callable,
    *args,
    tool_name: Optional[str] = None,
    **kwargs,
) -> list[TextContent]:
    """Execute a function with error handling.

    Wraps any async function and converts exceptions to MCP responses.

    Args:
        func: Async function to execute
        *args: Positional arguments for func
        tool_name: Tool name for error logging
        **kwargs: Keyword arguments for func

    Returns:
        Function result or error TextContent
    """
    try:
        return await func(*args, **kwargs)
    except Exception as e:
        return handle_mcp_error(e, tool_name=tool_name)
