"""Tests for blaster MCP server."""

import json
import pytest

from blaster.server import server, list_tools, call_tool


class TestServer:
    """Test suite for MCP server."""

    @pytest.mark.asyncio
    async def test_list_tools_returns_tools(self):
        """Test that list_tools returns expected tools."""
        tools = await list_tools()

        assert len(tools) == 5

        tool_names = [t.name for t in tools]
        assert "generate_outline" in tool_names
        assert "expand_section" in tool_names
        assert "check_completeness" in tool_names
        assert "score_engagement" in tool_names
        assert "format_for_platform" in tool_names

    @pytest.mark.asyncio
    async def test_list_tools_have_descriptions(self):
        """Test that all tools have descriptions."""
        tools = await list_tools()

        for tool in tools:
            assert tool.description is not None
            assert len(tool.description) > 10

    @pytest.mark.asyncio
    async def test_list_tools_have_schemas(self):
        """Test that all tools have input schemas."""
        tools = await list_tools()

        for tool in tools:
            assert tool.inputSchema is not None
            assert "type" in tool.inputSchema
            assert tool.inputSchema["type"] == "object"

    @pytest.mark.asyncio
    async def test_call_generate_outline(self, sample_outline_input):
        """Test calling generate_outline through server."""
        result = await call_tool("generate_outline", sample_outline_input)

        assert len(result) == 1
        assert result[0].type == "text"

        # Verify it's valid JSON
        output = json.loads(result[0].text)
        assert "title" in output
        assert "sections" in output

    @pytest.mark.asyncio
    async def test_call_expand_section(self, sample_expand_input):
        """Test calling expand_section through server."""
        result = await call_tool("expand_section", sample_expand_input)

        assert len(result) == 1
        assert result[0].type == "text"

        # Verify it's valid JSON
        output = json.loads(result[0].text)
        assert "title" in output
        assert "content" in output

    @pytest.mark.asyncio
    async def test_call_unknown_tool(self):
        """Test calling unknown tool raises error."""
        with pytest.raises(ValueError) as exc_info:
            await call_tool("unknown_tool", {})

        assert "Unknown tool" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_server_name(self):
        """Test server has correct name."""
        assert server.name == "blaster"
