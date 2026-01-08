"""Tests for generate_outline tool."""

import json
import pytest

from blaster.tools.generate_outline import generate_outline
from blaster.models.schemas import OutlineOutput, ContentType, AudienceLevel


class TestGenerateOutline:
    """Test suite for generate_outline tool."""

    @pytest.mark.asyncio
    async def test_basic_outline_generation(self, sample_outline_input):
        """Test basic outline generation with valid input."""
        result = await generate_outline(sample_outline_input)

        assert len(result) == 1
        assert result[0].type == "text"

        # Parse the output
        output_data = json.loads(result[0].text)
        output = OutlineOutput(**output_data)

        assert output.title == sample_outline_input["topic"]
        assert len(output.sections) > 0
        assert output.content_type == ContentType.TUTORIAL
        assert output.audience == AudienceLevel.INTERMEDIATE

    @pytest.mark.asyncio
    async def test_outline_has_required_sections(self, sample_outline_input):
        """Test that outline contains expected sections for tutorial type."""
        result = await generate_outline(sample_outline_input)
        output_data = json.loads(result[0].text)
        output = OutlineOutput(**output_data)

        section_titles = [s.title for s in output.sections]

        # Tutorials should have introduction and conclusion
        assert any("introduction" in t.lower() for t in section_titles)

    @pytest.mark.asyncio
    async def test_outline_word_count_targets(self, sample_outline_input):
        """Test that word count targets sum to approximately target length."""
        result = await generate_outline(sample_outline_input)
        output_data = json.loads(result[0].text)
        output = OutlineOutput(**output_data)

        total_words = sum(s.word_count_target for s in output.sections)

        # Should be within 20% of target
        target = sample_outline_input["target_length"]
        assert total_words >= target * 0.8
        assert total_words <= target * 1.2

    @pytest.mark.asyncio
    async def test_outline_with_minimal_input(self):
        """Test outline generation with minimal required input."""
        minimal_input = {
            "topic": "Simple Topic"
        }

        result = await generate_outline(minimal_input)

        assert len(result) == 1
        output_data = json.loads(result[0].text)
        output = OutlineOutput(**output_data)

        assert output.title == "Simple Topic"
        assert len(output.sections) > 0
        # Should use defaults
        assert output.content_type == ContentType.BLOG_POST
        assert output.audience == AudienceLevel.INTERMEDIATE

    @pytest.mark.asyncio
    async def test_outline_hook_varies_by_audience(self):
        """Test that hook changes based on audience level."""
        topic = "Testing Topic"

        beginner_input = {
            "topic": topic,
            "audience": "beginner",
        }
        advanced_input = {
            "topic": topic,
            "audience": "advanced",
        }

        beginner_result = await generate_outline(beginner_input)
        advanced_result = await generate_outline(advanced_input)

        beginner_output = OutlineOutput(**json.loads(beginner_result[0].text))
        advanced_output = OutlineOutput(**json.loads(advanced_result[0].text))

        # Hooks should be different for different audiences
        assert beginner_output.hook != advanced_output.hook

    @pytest.mark.asyncio
    async def test_outline_different_content_types(self):
        """Test outline structure varies by content type."""
        base_input = {"topic": "Test Topic", "target_length": 1000}

        blog_input = {**base_input, "content_type": "blog_post"}
        listicle_input = {**base_input, "content_type": "listicle"}

        blog_result = await generate_outline(blog_input)
        listicle_result = await generate_outline(listicle_input)

        blog_output = OutlineOutput(**json.loads(blog_result[0].text))
        listicle_output = OutlineOutput(**json.loads(listicle_result[0].text))

        # Different content types should have different section structures
        blog_sections = len(blog_output.sections)
        listicle_sections = len(listicle_output.sections)

        # Listicles typically have fewer meta-sections
        assert blog_sections != listicle_sections or blog_output.sections[0].title != listicle_output.sections[0].title

    @pytest.mark.asyncio
    async def test_outline_distributes_key_points(self, sample_outline_input):
        """Test that key points are distributed across sections."""
        result = await generate_outline(sample_outline_input)
        output_data = json.loads(result[0].text)
        output = OutlineOutput(**output_data)

        # Collect all key points from all sections
        all_section_points = []
        for section in output.sections:
            all_section_points.extend(section.key_points)

        # Should have some key points distributed
        assert len(all_section_points) > 0

    @pytest.mark.asyncio
    async def test_outline_conclusion_points(self, sample_outline_input):
        """Test that conclusion points are generated."""
        result = await generate_outline(sample_outline_input)
        output_data = json.loads(result[0].text)
        output = OutlineOutput(**output_data)

        assert len(output.conclusion_points) > 0

    @pytest.mark.asyncio
    async def test_outline_validation_error(self):
        """Test that invalid input returns error response."""
        invalid_input = {
            "topic": "ab",  # Too short (min_length=3)
        }

        result = await generate_outline(invalid_input)

        assert len(result) == 1
        # Should contain error information
        assert "error" in result[0].text.lower() or "validation" in result[0].text.lower()

    @pytest.mark.asyncio
    async def test_outline_empty_key_points(self):
        """Test outline generation with empty key points."""
        input_data = {
            "topic": "Topic Without Key Points",
            "key_points": [],
        }

        result = await generate_outline(input_data)
        output_data = json.loads(result[0].text)
        output = OutlineOutput(**output_data)

        assert output.title == input_data["topic"]
        assert len(output.sections) > 0
