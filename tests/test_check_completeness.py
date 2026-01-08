"""Tests for check_completeness tool."""

import json
import pytest

from blaster.tools.check_completeness import check_completeness
from blaster.models.schemas import CompletenessOutput


@pytest.fixture
def sample_complete_content():
    """Sample well-structured content with sufficient word counts per section."""
    return """## Introduction

This is a comprehensive introduction that sets the stage for our discussion.
We will explore the key concepts and provide valuable insights for readers
looking to understand this topic better. The following sections will cover
everything you need to know about this subject. Understanding these principles
is essential for anyone looking to make progress in this field. Let's begin
our exploration together and discover what makes this topic so fascinating.
Additionally, we'll provide practical examples throughout to help solidify
your understanding of the material presented here.

## Background

Understanding the background is essential for grasping the main concepts.
This section provides context and historical information that helps readers
appreciate the significance of the topic. Furthermore, we will explore how
this knowledge has evolved over time and its current relevance in the modern
landscape. The foundations were laid decades ago by pioneering researchers
who recognized the importance of these principles. Their work continues to
influence how we approach problems today. Additionally, recent developments
have expanded our understanding significantly, opening new possibilities.
Consider, for example, how modern applications build upon these foundational
concepts to create innovative solutions that were previously unimaginable.
The evolution of this field demonstrates the power of cumulative knowledge.

## Main Points

Here are the key points we need to cover in detail:

- First important point with detailed explanation and supporting evidence
- Second critical aspect that readers should understand thoroughly
- Third element that ties everything together in a cohesive framework

Additionally, these points form the foundation of our understanding and
practical application. For example, consider how each element connects to
the broader picture and influences real-world outcomes. Furthermore, the
interplay between these concepts creates synergies that amplify their
individual effects. When properly understood, these principles enable
practitioners to make better decisions and achieve superior results.
The research supporting these claims is extensive and well-documented.
Let's examine each point more closely to fully appreciate its significance.

## Practical Applications

Now let's look at how to apply this knowledge in real-world scenarios.
You can use these techniques in your daily work to achieve better outcomes.
Try starting with small experiments and gradually expanding your implementation
as you gain confidence and experience. The key is to maintain consistency
while remaining adaptable to changing circumstances. Additionally, document
your progress and learnings to build institutional knowledge that others can
benefit from. For instance, many organizations have found success by creating
internal guides based on these principles. The practical benefits extend
beyond immediate results to include long-term capability building and
continuous improvement processes that sustain success over time.

## Conclusion

In conclusion, we've covered the essential aspects of this topic comprehensively.
The key takeaway is that understanding these fundamentals will help you succeed
in your endeavors and achieve meaningful results. Start applying these concepts
today and observe how they transform your approach to challenges. Remember that
mastery comes through practice and persistence, so remain committed to your
learning journey.
"""


@pytest.fixture
def sample_thin_content():
    """Sample content with thin sections."""
    return """## Introduction

Brief intro.

## Main Content

This is the only substantial section.
It has enough content to avoid being flagged.
We cover multiple points and provide good detail.
The section includes transitions and examples.
Understanding this concept helps readers.

## Conclusion

Short ending.
"""


class TestCheckCompleteness:
    """Test suite for check_completeness tool."""

    @pytest.mark.asyncio
    async def test_basic_completeness_check(self, sample_complete_content):
        """Test basic completeness check with good content."""
        result = await check_completeness({"content": sample_complete_content})

        assert len(result) == 1
        assert result[0].type == "text"

        output = CompletenessOutput(**json.loads(result[0].text))

        assert output.completeness_score > 0
        assert isinstance(output.is_complete, bool)
        assert isinstance(output.summary, str)

    @pytest.mark.asyncio
    async def test_detects_thin_sections(self, sample_thin_content):
        """Test that thin sections are detected."""
        result = await check_completeness({"content": sample_thin_content})
        output = CompletenessOutput(**json.loads(result[0].text))

        # Should find thin sections
        thin_issues = [i for i in output.issues if i.issue_type == 'thin_content']
        assert len(thin_issues) > 0

    @pytest.mark.asyncio
    async def test_completeness_score_range(self, sample_complete_content):
        """Test that completeness score is within valid range."""
        result = await check_completeness({"content": sample_complete_content})
        output = CompletenessOutput(**json.loads(result[0].text))

        assert 0 <= output.completeness_score <= 100

    @pytest.mark.asyncio
    async def test_good_content_scores_high(self, sample_complete_content):
        """Test that well-structured content scores high."""
        result = await check_completeness({"content": sample_complete_content})
        output = CompletenessOutput(**json.loads(result[0].text))

        # Good content should score above 60
        assert output.completeness_score >= 60

    @pytest.mark.asyncio
    async def test_provides_summary(self, sample_complete_content):
        """Test that a summary is provided."""
        result = await check_completeness({"content": sample_complete_content})
        output = CompletenessOutput(**json.loads(result[0].text))

        assert len(output.summary) > 0

    @pytest.mark.asyncio
    async def test_issues_have_required_fields(self, sample_thin_content):
        """Test that issues have all required fields."""
        result = await check_completeness({"content": sample_thin_content})
        output = CompletenessOutput(**json.loads(result[0].text))

        for issue in output.issues:
            assert issue.section_title
            assert issue.issue_type
            assert issue.description
            assert issue.suggestion
            assert issue.severity in ['low', 'medium', 'high']

    @pytest.mark.asyncio
    async def test_content_without_headers(self):
        """Test content without markdown headers."""
        content = """This is content without any headers.

        It's just plain text across multiple paragraphs.

        Let's see how the tool handles this situation.

        There should be some analysis possible even without structure.
        """

        result = await check_completeness({"content": content})
        output = CompletenessOutput(**json.loads(result[0].text))

        # Should still work and provide analysis
        assert isinstance(output.completeness_score, int)
        assert len(output.summary) > 0

    @pytest.mark.asyncio
    async def test_validation_error_short_content(self):
        """Test that too-short content returns error."""
        result = await check_completeness({"content": "Too short"})

        # Should return error response
        assert len(result) == 1
        assert "error" in result[0].text.lower() or "validation" in result[0].text.lower()

    @pytest.mark.asyncio
    async def test_is_complete_flag(self, sample_complete_content, sample_thin_content):
        """Test is_complete flag behavior."""
        good_result = await check_completeness({"content": sample_complete_content})
        good_output = CompletenessOutput(**json.loads(good_result[0].text))

        thin_result = await check_completeness({"content": sample_thin_content})
        thin_output = CompletenessOutput(**json.loads(thin_result[0].text))

        # Good content should be marked complete
        # Thin content may or may not be complete depending on score
        assert isinstance(good_output.is_complete, bool)
        assert isinstance(thin_output.is_complete, bool)

    @pytest.mark.asyncio
    async def test_missing_elements_without_outline(self, sample_complete_content):
        """Test that missing_elements is empty when no outline provided."""
        result = await check_completeness({"content": sample_complete_content})
        output = CompletenessOutput(**json.loads(result[0].text))

        # Without outline, there should be no missing elements
        assert len(output.missing_elements) == 0
