"""blaster - MCP Server

Collaborative content structuring agent that transforms sparse user input
into full, engaging articles.

Part of the Teletran1 ecosystem.
"""

import asyncio
import logging
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from .utils.logger import setup_logger
from .tools.generate_outline import generate_outline, GenerateOutlineSchema
from .tools.expand_section import expand_section, ExpandSectionSchema
from .tools.check_completeness import check_completeness, CheckCompletenessSchema
from .tools.score_engagement import score_engagement, ScoreEngagementSchema
from .tools.format_for_platform import format_for_platform, FormatForPlatformSchema

# Initialize logger
logger = setup_logger("blaster")

# Initialize MCP server
server = Server("blaster")


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools.

    Returns:
        List of Tool definitions for MCP protocol
    """
    return [
        Tool(
            name="generate_outline",
            description="Generate a structured article outline from a topic. Transforms a topic and key points into a structured outline with sections, suggested content, and word count targets.",
            inputSchema=GenerateOutlineSchema.model_json_schema(),
        ),
        Tool(
            name="expand_section",
            description="Expand a brief section description into full content. Transforms a section title and description into well-written content with examples and smooth transitions.",
            inputSchema=ExpandSectionSchema.model_json_schema(),
        ),
        Tool(
            name="check_completeness",
            description="Check article content for completeness. Identifies thin sections needing expansion, missing elements from outline, and provides a completeness score.",
            inputSchema=CheckCompletenessSchema.model_json_schema(),
        ),
        Tool(
            name="score_engagement",
            description="Score content for engagement quality. Analyzes hook effectiveness, flow, takeaways, headline, and structure. Returns detailed scores and improvement suggestions.",
            inputSchema=ScoreEngagementSchema.model_json_schema(),
        ),
        Tool(
            name="format_for_platform",
            description="Format content for a specific publishing platform. Optimizes for LinkedIn, Medium, Dev.to, Twitter, or generic use with appropriate formatting, hashtags, and character limits.",
            inputSchema=FormatForPlatformSchema.model_json_schema(),
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle tool calls.

    Args:
        name: Name of the tool to execute
        arguments: Tool arguments

    Returns:
        List of TextContent with result

    Raises:
        ValueError: If tool name is unknown
    """
    logger.info(f"Tool called: {name}", extra={"tool": name, "has_args": bool(arguments)})

    match name:
        case "generate_outline":
            return await generate_outline(arguments)
        case "expand_section":
            return await expand_section(arguments)
        case "check_completeness":
            return await check_completeness(arguments)
        case "score_engagement":
            return await score_engagement(arguments)
        case "format_for_platform":
            return await format_for_platform(arguments)
        case _:
            raise ValueError(f"Unknown tool: {name}")


async def run_server():
    """Run the MCP server using stdio transport."""
    logger.info("Starting blaster MCP server")

    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )


def main():
    """Main entry point."""
    asyncio.run(run_server())


if __name__ == "__main__":
    main()
