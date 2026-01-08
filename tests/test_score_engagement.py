"""Tests for score_engagement tool."""

import json
import pytest

from blaster.tools.score_engagement import score_engagement
from blaster.models.schemas import EngagementOutput, Platform


@pytest.fixture
def sample_engaging_content():
    """Sample highly engaging content."""
    return """## How to Build Better Habits in Just 5 Minutes a Day

Have you ever wondered why some people seem to effortlessly maintain good habits while others struggle? The secret isn't willpower—it's about understanding how your brain actually works.

## The Science Behind Habit Formation

First, let's understand what happens in your brain when you form a habit. Research shows that habits are formed through a three-step loop:

1. **Cue** - The trigger that initiates the behavior
2. **Routine** - The behavior itself
3. **Reward** - The benefit you gain from the behavior

For example, consider the habit of checking your phone. The cue might be boredom, the routine is scrolling social media, and the reward is the dopamine hit from new notifications.

## Practical Steps to Start Today

Here's how you can apply this knowledge immediately:

- Start small: Pick one tiny habit to build
- Stack habits: Attach new habits to existing routines
- Make it obvious: Use visual cues in your environment

Additionally, try tracking your progress. Research indicates that people who track their habits are 40% more likely to succeed.

## The Bottom Line

Building better habits doesn't require massive willpower changes. Instead, focus on small, consistent actions that leverage how your brain naturally works.

Ready to start? Comment below with the one habit you'll begin building today!
"""


@pytest.fixture
def sample_weak_content():
    """Sample content with engagement issues."""
    return """This article will discuss habits.

Habits are things people do regularly.

Some habits are good. Some habits are bad.

You should try to have good habits.

That is all about habits.
"""


class TestScoreEngagement:
    """Test suite for score_engagement tool."""

    @pytest.mark.asyncio
    async def test_basic_engagement_scoring(self, sample_engaging_content):
        """Test basic engagement scoring with good content."""
        result = await score_engagement({
            "content": sample_engaging_content,
            "title": "How to Build Better Habits in Just 5 Minutes a Day",
            "platform": "linkedin",
        })

        assert len(result) == 1
        assert result[0].type == "text"

        output = EngagementOutput(**json.loads(result[0].text))

        assert 0 <= output.overall_score <= 100
        assert output.scores is not None

    @pytest.mark.asyncio
    async def test_all_score_components(self, sample_engaging_content):
        """Test that all score components are present."""
        result = await score_engagement({
            "content": sample_engaging_content,
            "platform": "generic",
        })
        output = EngagementOutput(**json.loads(result[0].text))

        # Check all score components
        assert 0 <= output.scores.hook_score <= 100
        assert 0 <= output.scores.flow_score <= 100
        assert 0 <= output.scores.takeaway_score <= 100
        assert 0 <= output.scores.headline_score <= 100
        assert 0 <= output.scores.structure_score <= 100

    @pytest.mark.asyncio
    async def test_engaging_content_scores_well(self, sample_engaging_content):
        """Test that engaging content gets good scores."""
        result = await score_engagement({
            "content": sample_engaging_content,
            "title": "How to Build Better Habits in Just 5 Minutes a Day",
            "platform": "linkedin",
        })
        output = EngagementOutput(**json.loads(result[0].text))

        # Engaging content should score above average
        assert output.overall_score >= 50

    @pytest.mark.asyncio
    async def test_weak_content_scores_lower(self, sample_weak_content):
        """Test that weak content gets lower scores."""
        result = await score_engagement({
            "content": sample_weak_content,
            "platform": "generic",
        })
        output = EngagementOutput(**json.loads(result[0].text))

        # Weak content should score lower
        assert output.overall_score < 70

    @pytest.mark.asyncio
    async def test_provides_strengths(self, sample_engaging_content):
        """Test that strengths are identified."""
        result = await score_engagement({
            "content": sample_engaging_content,
            "title": "How to Build Better Habits",
            "platform": "linkedin",
        })
        output = EngagementOutput(**json.loads(result[0].text))

        assert isinstance(output.strengths, list)
        assert len(output.strengths) > 0

    @pytest.mark.asyncio
    async def test_provides_improvements(self, sample_weak_content):
        """Test that improvements are suggested."""
        result = await score_engagement({
            "content": sample_weak_content,
            "platform": "generic",
        })
        output = EngagementOutput(**json.loads(result[0].text))

        assert isinstance(output.improvements, list)

    @pytest.mark.asyncio
    async def test_platform_fit_assessment(self, sample_engaging_content):
        """Test platform fit is assessed."""
        result = await score_engagement({
            "content": sample_engaging_content,
            "platform": "linkedin",
        })
        output = EngagementOutput(**json.loads(result[0].text))

        assert len(output.platform_fit) > 0
        assert "linkedin" in output.platform_fit.lower()

    @pytest.mark.asyncio
    async def test_different_platforms(self, sample_engaging_content):
        """Test scoring for different platforms."""
        platforms = ["linkedin", "medium", "dev_to", "twitter", "generic"]

        for platform in platforms:
            result = await score_engagement({
                "content": sample_engaging_content,
                "platform": platform,
            })
            output = EngagementOutput(**json.loads(result[0].text))

            assert output.overall_score > 0
            assert platform.replace("_", ".") in output.platform_fit.lower() or platform in output.platform_fit.lower()

    @pytest.mark.asyncio
    async def test_headline_scoring_with_title(self):
        """Test headline scoring with good title."""
        content = "This is some basic content that we are testing."
        good_title = "7 Proven Ways to Boost Your Productivity"

        result = await score_engagement({
            "content": content * 10,  # Make content long enough
            "title": good_title,
            "platform": "generic",
        })
        output = EngagementOutput(**json.loads(result[0].text))

        # Title with number and power words should score well
        assert output.scores.headline_score >= 50

    @pytest.mark.asyncio
    async def test_headline_scoring_without_title(self, sample_engaging_content):
        """Test headline scoring without title."""
        result = await score_engagement({
            "content": sample_engaging_content,
            "platform": "generic",
        })
        output = EngagementOutput(**json.loads(result[0].text))

        # Should still provide a headline score
        assert output.scores.headline_score == 50  # Base score when no title

    @pytest.mark.asyncio
    async def test_validation_error_short_content(self):
        """Test validation error for too-short content."""
        result = await score_engagement({
            "content": "Too short",
            "platform": "generic",
        })

        assert len(result) == 1
        assert "error" in result[0].text.lower() or "validation" in result[0].text.lower()

    @pytest.mark.asyncio
    async def test_hook_detection_question(self):
        """Test that question opening is detected."""
        content = """Have you ever thought about this?

        This is the rest of the content that follows the question.
        We continue with more information and details.
        """ * 5  # Make long enough

        result = await score_engagement({
            "content": content,
            "platform": "generic",
        })
        output = EngagementOutput(**json.loads(result[0].text))

        # Question opening should boost hook score
        assert output.scores.hook_score >= 50

    @pytest.mark.asyncio
    async def test_structure_detection(self, sample_engaging_content):
        """Test that good structure is detected."""
        result = await score_engagement({
            "content": sample_engaging_content,
            "platform": "generic",
        })
        output = EngagementOutput(**json.loads(result[0].text))

        # Well-structured content should have good structure score
        assert output.scores.structure_score >= 50
