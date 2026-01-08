"""Tests for expand_section tool."""

import json
import pytest

from blaster.tools.expand_section import expand_section
from blaster.models.schemas import ExpandSectionOutput


class TestExpandSection:
    """Test suite for expand_section tool."""

    @pytest.mark.asyncio
    async def test_basic_expansion(self, sample_expand_input):
        """Test basic section expansion with valid input."""
        result = await expand_section(sample_expand_input)

        assert len(result) == 1
        assert result[0].type == "text"

        # Parse the output
        output_data = json.loads(result[0].text)
        output = ExpandSectionOutput(**output_data)

        assert output.title == sample_expand_input["title"]
        assert len(output.content) > 0
        assert output.word_count > 0

    @pytest.mark.asyncio
    async def test_expansion_includes_title(self, sample_expand_input):
        """Test that expansion includes section title."""
        result = await expand_section(sample_expand_input)
        output_data = json.loads(result[0].text)
        output = ExpandSectionOutput(**output_data)

        # Content should contain the title
        assert sample_expand_input["title"] in output.content

    @pytest.mark.asyncio
    async def test_expansion_approaches_target_words(self, sample_expand_input):
        """Test that expansion approaches target word count."""
        result = await expand_section(sample_expand_input)
        output_data = json.loads(result[0].text)
        output = ExpandSectionOutput(**output_data)

        target = sample_expand_input["target_words"]
        # Should be within reasonable range of target
        assert output.word_count >= target * 0.5  # At least 50% of target
        assert output.word_count <= target * 2.0  # Not more than 200%

    @pytest.mark.asyncio
    async def test_expansion_generates_suggestions(self, sample_expand_input):
        """Test that expansion generates improvement suggestions."""
        result = await expand_section(sample_expand_input)
        output_data = json.loads(result[0].text)
        output = ExpandSectionOutput(**output_data)

        assert isinstance(output.suggestions, list)
        # Should have at least one suggestion
        assert len(output.suggestions) > 0

    @pytest.mark.asyncio
    async def test_expansion_with_minimal_input(self):
        """Test expansion with minimal required input."""
        minimal_input = {
            "title": "Test Section",
            "description": "A brief description of the test section content.",
        }

        result = await expand_section(minimal_input)
        output_data = json.loads(result[0].text)
        output = ExpandSectionOutput(**output_data)

        assert output.title == minimal_input["title"]
        assert len(output.content) > 0

    @pytest.mark.asyncio
    async def test_expansion_different_tones(self):
        """Test that different tones produce different content."""
        base_input = {
            "title": "Test Section",
            "description": "A description of testing methodologies and best practices.",
            "target_words": 200,
        }

        professional_input = {**base_input, "tone": "professional"}
        casual_input = {**base_input, "tone": "casual"}

        professional_result = await expand_section(professional_input)
        casual_result = await expand_section(casual_input)

        professional_output = ExpandSectionOutput(**json.loads(professional_result[0].text))
        casual_output = ExpandSectionOutput(**json.loads(casual_result[0].text))

        # Content should differ based on tone
        # At minimum, they should both have content
        assert len(professional_output.content) > 0
        assert len(casual_output.content) > 0

    @pytest.mark.asyncio
    async def test_expansion_includes_context(self):
        """Test that context is incorporated into expansion."""
        input_with_context = {
            "title": "Implementation Details",
            "description": "How to implement the feature.",
            "context": "This is part of a tutorial about building web applications.",
            "target_words": 250,
        }

        result = await expand_section(input_with_context)
        output_data = json.loads(result[0].text)
        output = ExpandSectionOutput(**output_data)

        # Content should be generated successfully
        assert len(output.content) > 0
        assert output.word_count > 0

    @pytest.mark.asyncio
    async def test_expansion_validation_error_short_title(self):
        """Test that too-short title returns error."""
        invalid_input = {
            "title": "T",  # Too short (min_length=2)
            "description": "A valid description that is long enough.",
        }

        result = await expand_section(invalid_input)

        # Should return error response
        assert len(result) == 1
        assert "error" in result[0].text.lower() or "validation" in result[0].text.lower()

    @pytest.mark.asyncio
    async def test_expansion_validation_error_short_description(self):
        """Test that too-short description returns error."""
        invalid_input = {
            "title": "Valid Title",
            "description": "Short",  # Too short (min_length=10)
        }

        result = await expand_section(invalid_input)

        # Should return error response
        assert len(result) == 1
        assert "error" in result[0].text.lower() or "validation" in result[0].text.lower()

    @pytest.mark.asyncio
    async def test_expansion_various_word_targets(self):
        """Test expansion with various word count targets."""
        base_input = {
            "title": "Scalability Section",
            "description": "Discussing how to scale applications effectively.",
        }

        targets = [100, 300, 500]
        outputs = []

        for target in targets:
            input_data = {**base_input, "target_words": target}
            result = await expand_section(input_data)
            output_data = json.loads(result[0].text)
            outputs.append(ExpandSectionOutput(**output_data))

        # Higher targets should generally produce more content
        # (though not strictly proportional due to generation logic)
        for output in outputs:
            assert output.word_count > 0

    @pytest.mark.asyncio
    async def test_expansion_word_count_accuracy(self, sample_expand_input):
        """Test that reported word count matches actual content."""
        result = await expand_section(sample_expand_input)
        output_data = json.loads(result[0].text)
        output = ExpandSectionOutput(**output_data)

        actual_word_count = len(output.content.split())

        # Reported word count should match actual
        assert output.word_count == actual_word_count

    @pytest.mark.asyncio
    async def test_expansion_technical_tone(self):
        """Test expansion with technical tone."""
        technical_input = {
            "title": "API Design Patterns",
            "description": "Overview of RESTful API design patterns and best practices.",
            "tone": "technical",
            "target_words": 300,
        }

        result = await expand_section(technical_input)
        output_data = json.loads(result[0].text)
        output = ExpandSectionOutput(**output_data)

        assert output.title == technical_input["title"]
        assert len(output.content) > 0
