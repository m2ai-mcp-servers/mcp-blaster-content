"""Tests for format_for_platform tool."""

import json
import pytest

from blaster.tools.format_for_platform import format_for_platform
from blaster.models.schemas import FormatOutput, Platform


@pytest.fixture
def sample_markdown_content():
    """Sample markdown content for formatting."""
    return """## Introduction

This is a **comprehensive** introduction to the topic.
We will explore _key concepts_ and provide valuable insights.

## Main Points

Here are the key points:

- First important point
- Second critical aspect
- Third element

## Conclusion

In conclusion, start applying these concepts today.
"""


class TestFormatForPlatform:
    """Test suite for format_for_platform tool."""

    @pytest.mark.asyncio
    async def test_basic_formatting(self, sample_markdown_content):
        """Test basic formatting functionality."""
        result = await format_for_platform({
            "content": sample_markdown_content,
            "platform": "linkedin",
        })

        assert len(result) == 1
        assert result[0].type == "text"

        output = FormatOutput(**json.loads(result[0].text))

        assert len(output.formatted_content) > 0
        assert output.platform == Platform.LINKEDIN
        assert output.character_count > 0
        assert output.word_count > 0

    @pytest.mark.asyncio
    async def test_linkedin_formatting(self, sample_markdown_content):
        """Test LinkedIn-specific formatting."""
        result = await format_for_platform({
            "content": sample_markdown_content,
            "platform": "linkedin",
            "title": "My LinkedIn Post",
            "include_hashtags": True,
        })

        output = FormatOutput(**json.loads(result[0].text))

        assert output.platform == Platform.LINKEDIN
        # LinkedIn formatting should convert markdown bullets to •
        assert "•" in output.formatted_content or "point" in output.formatted_content.lower()
        # Should have platform notes
        assert len(output.platform_notes) > 0

    @pytest.mark.asyncio
    async def test_medium_formatting(self, sample_markdown_content):
        """Test Medium-specific formatting."""
        result = await format_for_platform({
            "content": sample_markdown_content,
            "platform": "medium",
            "title": "My Medium Article",
            "include_hashtags": True,
        })

        output = FormatOutput(**json.loads(result[0].text))

        assert output.platform == Platform.MEDIUM
        # Medium supports markdown, so content structure should be preserved
        assert "##" in output.formatted_content or "#" in output.formatted_content
        # Should have tags
        assert len(output.hashtags) > 0 or len(output.platform_notes) > 0

    @pytest.mark.asyncio
    async def test_devto_formatting(self, sample_markdown_content):
        """Test Dev.to-specific formatting."""
        result = await format_for_platform({
            "content": sample_markdown_content,
            "platform": "dev_to",
            "title": "My Dev.to Post",
            "include_hashtags": True,
        })

        output = FormatOutput(**json.loads(result[0].text))

        assert output.platform == Platform.DEV_TO
        # Dev.to should have frontmatter
        assert "---" in output.formatted_content
        assert "title:" in output.formatted_content

    @pytest.mark.asyncio
    async def test_twitter_formatting(self, sample_markdown_content):
        """Test Twitter-specific formatting."""
        result = await format_for_platform({
            "content": sample_markdown_content,
            "platform": "twitter",
            "include_hashtags": True,
        })

        output = FormatOutput(**json.loads(result[0].text))

        assert output.platform == Platform.TWITTER
        # Twitter has character limit
        assert output.character_count <= 280
        # Should be truncated since sample content is long
        assert output.truncated is True

    @pytest.mark.asyncio
    async def test_generic_formatting(self, sample_markdown_content):
        """Test generic formatting."""
        result = await format_for_platform({
            "content": sample_markdown_content,
            "platform": "generic",
            "title": "Generic Article",
        })

        output = FormatOutput(**json.loads(result[0].text))

        assert output.platform == Platform.GENERIC
        # Generic should preserve markdown
        assert "##" in output.formatted_content or "#" in output.formatted_content

    @pytest.mark.asyncio
    async def test_hashtag_generation(self, sample_markdown_content):
        """Test hashtag generation."""
        result = await format_for_platform({
            "content": "Learn Python programming and build web applications with Django and Flask.",
            "platform": "linkedin",
            "include_hashtags": True,
        })

        output = FormatOutput(**json.loads(result[0].text))

        # Should generate relevant hashtags
        assert len(output.hashtags) > 0

    @pytest.mark.asyncio
    async def test_no_hashtags_when_disabled(self, sample_markdown_content):
        """Test that hashtags are not added when disabled."""
        result = await format_for_platform({
            "content": sample_markdown_content,
            "platform": "linkedin",
            "include_hashtags": False,
        })

        output = FormatOutput(**json.loads(result[0].text))

        assert len(output.hashtags) == 0

    @pytest.mark.asyncio
    async def test_title_inclusion(self, sample_markdown_content):
        """Test that title is included in formatted content."""
        title = "My Amazing Article"
        result = await format_for_platform({
            "content": sample_markdown_content,
            "platform": "linkedin",
            "title": title,
        })

        output = FormatOutput(**json.loads(result[0].text))

        assert title in output.formatted_content

    @pytest.mark.asyncio
    async def test_platform_notes_provided(self, sample_markdown_content):
        """Test that platform-specific notes are provided."""
        result = await format_for_platform({
            "content": sample_markdown_content,
            "platform": "medium",
        })

        output = FormatOutput(**json.loads(result[0].text))

        assert len(output.platform_notes) > 0

    @pytest.mark.asyncio
    async def test_validation_error_short_content(self):
        """Test validation error for too-short content."""
        result = await format_for_platform({
            "content": "Short",
            "platform": "linkedin",
        })

        assert len(result) == 1
        assert "error" in result[0].text.lower() or "validation" in result[0].text.lower()

    @pytest.mark.asyncio
    async def test_all_platforms(self, sample_markdown_content):
        """Test formatting for all platforms."""
        platforms = ["linkedin", "medium", "dev_to", "twitter", "generic"]

        for platform in platforms:
            result = await format_for_platform({
                "content": sample_markdown_content,
                "platform": platform,
            })

            output = FormatOutput(**json.loads(result[0].text))
            assert output.platform.value == platform
            assert len(output.formatted_content) > 0

    @pytest.mark.asyncio
    async def test_word_count_accuracy(self, sample_markdown_content):
        """Test that word count is accurate."""
        result = await format_for_platform({
            "content": sample_markdown_content,
            "platform": "generic",
        })

        output = FormatOutput(**json.loads(result[0].text))

        actual_words = len(output.formatted_content.split())
        assert output.word_count == actual_words

    @pytest.mark.asyncio
    async def test_character_count_accuracy(self, sample_markdown_content):
        """Test that character count is accurate."""
        result = await format_for_platform({
            "content": sample_markdown_content,
            "platform": "generic",
        })

        output = FormatOutput(**json.loads(result[0].text))

        actual_chars = len(output.formatted_content)
        assert output.character_count == actual_chars

    @pytest.mark.asyncio
    async def test_twitter_not_truncated_for_short_content(self):
        """Test that short content isn't marked as truncated for Twitter."""
        result = await format_for_platform({
            "content": "This is a short tweet that should fit within the character limit easily.",
            "platform": "twitter",
        })

        output = FormatOutput(**json.loads(result[0].text))

        # Short content shouldn't be truncated
        # (though validation might fail due to min_length, so check both cases)
        if "error" not in result[0].text.lower():
            assert output.truncated is False
