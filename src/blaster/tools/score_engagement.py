"""score_engagement - Score content for engagement quality.

Analyzes content for hook effectiveness, flow, takeaways, headline quality,
and structure to provide engagement scores.
"""

import json
import logging
import re
from typing import Any

from mcp.types import TextContent
from pydantic import ValidationError

from ..models.schemas import (
    EngagementInput,
    EngagementOutput,
    EngagementScores,
    Platform,
)
from ..errors import handle_mcp_error

logger = logging.getLogger("blaster")

# Export schema for MCP registration
ScoreEngagementSchema = EngagementInput


# Platform-specific engagement factors
PLATFORM_FACTORS = {
    Platform.LINKEDIN: {
        'ideal_length': (800, 1500),
        'prefers_lists': True,
        'prefers_personal_stories': True,
        'hashtag_count': (3, 5),
    },
    Platform.MEDIUM: {
        'ideal_length': (1500, 3000),
        'prefers_lists': True,
        'prefers_personal_stories': True,
        'hashtag_count': (0, 5),
    },
    Platform.DEV_TO: {
        'ideal_length': (1000, 3000),
        'prefers_lists': True,
        'prefers_code_blocks': True,
        'hashtag_count': (3, 4),
    },
    Platform.TWITTER: {
        'ideal_length': (100, 280),
        'prefers_lists': False,
        'prefers_brevity': True,
        'hashtag_count': (1, 3),
    },
    Platform.GENERIC: {
        'ideal_length': (500, 2500),
        'prefers_lists': True,
        'hashtag_count': (0, 10),
    },
}


def _score_hook(content: str) -> tuple[int, list[str]]:
    """Score the opening hook effectiveness.

    Returns (score, feedback_list).
    """
    score = 50  # Base score
    feedback = []

    # Get first 200 characters (approximate first paragraph)
    first_part = content[:500].lower()

    # Check for question opening (engaging)
    if '?' in first_part[:200]:
        score += 15
        feedback.append("Uses question to engage reader")

    # Check for personal/relatable start
    personal_indicators = ['you', 'your', "you're", "you've"]
    if any(word in first_part[:100] for word in personal_indicators):
        score += 10
        feedback.append("Addresses reader directly")

    # Check for strong action verbs
    action_verbs = ['imagine', 'discover', 'learn', 'build', 'create', 'unlock', 'master']
    if any(verb in first_part for verb in action_verbs):
        score += 10
        feedback.append("Uses strong action words")

    # Check for numbers/statistics (attention-grabbing)
    if re.search(r'\d+', first_part[:200]):
        score += 8
        feedback.append("Includes concrete numbers")

    # Check for bold claims or controversy
    bold_indicators = ['actually', 'truth', 'myth', 'secret', 'nobody', 'everyone']
    if any(indicator in first_part for indicator in bold_indicators):
        score += 7
        feedback.append("Makes bold or intriguing claims")

    # Penalize weak openings
    weak_starts = ['this article', 'in this post', 'today i will', 'this blog']
    if any(start in first_part[:100] for start in weak_starts):
        score -= 15
        feedback.append("Opening is too generic")

    return min(100, max(0, score)), feedback


def _score_flow(content: str) -> tuple[int, list[str]]:
    """Score content flow and readability.

    Returns (score, feedback_list).
    """
    score = 50
    feedback = []

    paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]

    # Check paragraph length variety
    para_lengths = [len(p.split()) for p in paragraphs if len(p) > 20]
    if para_lengths:
        avg_length = sum(para_lengths) / len(para_lengths)

        if 50 <= avg_length <= 150:
            score += 15
            feedback.append("Good paragraph length")
        elif avg_length > 200:
            score -= 10
            feedback.append("Paragraphs may be too long")
        elif avg_length < 30:
            score -= 5
            feedback.append("Paragraphs are quite short")

    # Check for transition words
    transition_words = [
        'however', 'therefore', 'furthermore', 'additionally', 'moreover',
        'first', 'second', 'finally', 'next', 'then', 'meanwhile'
    ]
    content_lower = content.lower()
    transition_count = sum(1 for word in transition_words if word in content_lower)

    if transition_count >= 3:
        score += 15
        feedback.append("Good use of transitions")
    elif transition_count == 0:
        score -= 10
        feedback.append("Could use more transitions between ideas")

    # Check for headings/structure
    headings = re.findall(r'^#{2,3}\s+.+', content, re.MULTILINE)
    if len(headings) >= 3:
        score += 15
        feedback.append("Well-structured with clear sections")
    elif len(headings) == 0 and len(content) > 500:
        score -= 10
        feedback.append("Consider adding section headings")

    # Check for variety in sentence length
    sentences = re.split(r'[.!?]', content)
    sentences = [s.strip() for s in sentences if s.strip()]
    if sentences:
        sent_lengths = [len(s.split()) for s in sentences]
        if len(set(sent_lengths)) > len(sent_lengths) * 0.5:
            score += 10
            feedback.append("Good sentence variety")

    return min(100, max(0, score)), feedback


def _score_takeaways(content: str) -> tuple[int, list[str]]:
    """Score value and actionable takeaways.

    Returns (score, feedback_list).
    """
    score = 50
    feedback = []

    content_lower = content.lower()

    # Check for actionable language
    action_phrases = [
        'you can', 'try this', 'start by', 'here\'s how', 'step',
        'to do this', 'implement', 'apply', 'use this', 'follow'
    ]
    action_count = sum(1 for phrase in action_phrases if phrase in content_lower)

    if action_count >= 5:
        score += 20
        feedback.append("Highly actionable content")
    elif action_count >= 2:
        score += 10
        feedback.append("Some actionable elements")
    else:
        feedback.append("Could be more actionable")

    # Check for lists (easy takeaways)
    list_items = re.findall(r'^\s*[-*•]\s+', content, re.MULTILINE)
    numbered_items = re.findall(r'^\s*\d+[.)]\s+', content, re.MULTILINE)
    total_list_items = len(list_items) + len(numbered_items)

    if total_list_items >= 5:
        score += 15
        feedback.append("Good use of lists for clarity")
    elif total_list_items >= 2:
        score += 8
        feedback.append("Some list formatting")

    # Check for conclusion/summary
    if 'conclusion' in content_lower or 'summary' in content_lower or 'key takeaway' in content_lower:
        score += 10
        feedback.append("Has clear conclusion/summary")

    # Check for calls to action
    cta_phrases = ['subscribe', 'follow', 'comment', 'share', 'try', 'start', 'join']
    if any(phrase in content_lower[-500:] for phrase in cta_phrases):
        score += 10
        feedback.append("Includes call to action")

    return min(100, max(0, score)), feedback


def _score_headline(title: str) -> tuple[int, list[str]]:
    """Score headline/title effectiveness.

    Returns (score, feedback_list).
    """
    if not title:
        return 50, ["No title provided for analysis"]

    score = 50
    feedback = []
    title_lower = title.lower()

    # Check length (optimal 6-12 words)
    word_count = len(title.split())
    if 6 <= word_count <= 12:
        score += 15
        feedback.append("Good headline length")
    elif word_count < 4:
        score -= 10
        feedback.append("Headline might be too short")
    elif word_count > 15:
        score -= 10
        feedback.append("Headline might be too long")

    # Check for numbers (headlines with numbers perform well)
    if re.search(r'\d+', title):
        score += 15
        feedback.append("Uses numbers (proven engagement booster)")

    # Check for power words
    power_words = [
        'how', 'why', 'what', 'guide', 'ultimate', 'essential',
        'best', 'top', 'secret', 'proven', 'simple', 'easy',
        'quick', 'complete', 'powerful'
    ]
    power_count = sum(1 for word in power_words if word in title_lower)
    if power_count >= 2:
        score += 15
        feedback.append("Uses multiple power words")
    elif power_count == 1:
        score += 8
        feedback.append("Uses a power word")

    # Check for question format
    if '?' in title:
        score += 10
        feedback.append("Question format can boost curiosity")

    # Check for 'how to' format
    if 'how to' in title_lower:
        score += 10
        feedback.append("'How to' format is highly searchable")

    return min(100, max(0, score)), feedback


def _score_structure(content: str) -> tuple[int, list[str]]:
    """Score overall structure and formatting.

    Returns (score, feedback_list).
    """
    score = 50
    feedback = []

    # Check for headers
    headers = re.findall(r'^#{1,3}\s+.+', content, re.MULTILINE)
    if len(headers) >= 4:
        score += 15
        feedback.append("Well-organized with clear sections")
    elif len(headers) >= 2:
        score += 8
        feedback.append("Has some structure")
    elif len(content) > 800:
        score -= 10
        feedback.append("Long content should have more sections")

    # Check for code blocks (technical content)
    code_blocks = re.findall(r'```[\s\S]*?```', content)
    if code_blocks:
        score += 10
        feedback.append("Includes code examples")

    # Check for emphasis (bold/italic)
    emphasis = re.findall(r'\*\*[^*]+\*\*|\*[^*]+\*|__[^_]+__|_[^_]+_', content)
    if len(emphasis) >= 3:
        score += 8
        feedback.append("Good use of text emphasis")

    # Check for images/links (indicated by markdown)
    images = re.findall(r'!\[.*?\]\(.*?\)', content)
    links = re.findall(r'\[.*?\]\(.*?\)', content)
    if images:
        score += 10
        feedback.append("Includes images")
    if len(links) >= 2:
        score += 5
        feedback.append("Includes helpful links")

    # Check for whitespace/readability
    lines = content.split('\n')
    blank_lines = sum(1 for line in lines if not line.strip())
    if blank_lines >= len(lines) * 0.1:
        score += 5
        feedback.append("Good visual spacing")

    return min(100, max(0, score)), feedback


def _calculate_platform_fit(
    content: str,
    platform: Platform,
    scores: EngagementScores
) -> str:
    """Calculate how well content fits the target platform."""
    factors = PLATFORM_FACTORS.get(platform, PLATFORM_FACTORS[Platform.GENERIC])

    word_count = len(content.split())
    ideal_min, ideal_max = factors['ideal_length']

    fit_notes = []

    # Length check
    if ideal_min <= word_count <= ideal_max:
        fit_notes.append("Length is ideal for platform")
    elif word_count < ideal_min:
        fit_notes.append(f"Content might be too short (recommended: {ideal_min}+ words)")
    else:
        fit_notes.append(f"Content might be too long (recommended: under {ideal_max} words)")

    # Average score assessment
    avg_score = (
        scores.hook_score + scores.flow_score + scores.takeaway_score +
        scores.headline_score + scores.structure_score
    ) / 5

    if avg_score >= 75:
        fit_notes.insert(0, "Excellent fit for " + platform.value)
    elif avg_score >= 60:
        fit_notes.insert(0, "Good fit for " + platform.value)
    else:
        fit_notes.insert(0, "May need adjustments for " + platform.value)

    return "; ".join(fit_notes)


def _compile_improvements(
    hook_feedback: list[str],
    flow_feedback: list[str],
    takeaway_feedback: list[str],
    headline_feedback: list[str],
    structure_feedback: list[str],
    scores: EngagementScores,
) -> list[str]:
    """Compile improvement suggestions based on lowest scores."""
    improvements = []

    score_map = [
        (scores.hook_score, "hook", hook_feedback),
        (scores.flow_score, "flow", flow_feedback),
        (scores.takeaway_score, "takeaways", takeaway_feedback),
        (scores.headline_score, "headline", headline_feedback),
        (scores.structure_score, "structure", structure_feedback),
    ]

    # Sort by score (lowest first)
    score_map.sort(key=lambda x: x[0])

    # Add improvement suggestions for lowest scoring areas
    for score, area, feedback in score_map[:3]:  # Top 3 areas to improve
        if score < 70:
            # Find negative feedback items
            for item in feedback:
                if any(neg in item.lower() for neg in ['could', 'might', 'consider', 'too', 'should', 'no ']):
                    improvements.append(f"[{area.title()}] {item}")

    if not improvements:
        improvements.append("Content is well-optimized overall")

    return improvements[:5]  # Max 5 improvements


def _compile_strengths(
    hook_feedback: list[str],
    flow_feedback: list[str],
    takeaway_feedback: list[str],
    headline_feedback: list[str],
    structure_feedback: list[str],
    scores: EngagementScores,
) -> list[str]:
    """Compile strengths based on positive feedback."""
    strengths = []

    all_feedback = hook_feedback + flow_feedback + takeaway_feedback + headline_feedback + structure_feedback

    positive_words = ['good', 'well', 'uses', 'includes', 'has', 'excellent', 'highly', 'proven']

    for item in all_feedback:
        if any(word in item.lower() for word in positive_words):
            strengths.append(item)

    return strengths[:5] if strengths else ["Content has a solid foundation"]


async def score_engagement(arguments: dict[str, Any]) -> list[TextContent]:
    """Score content for engagement quality.

    Args:
        arguments: Tool arguments from MCP call containing:
            - content: The article content to score
            - platform: Target platform for optimization
            - title: Article title for headline scoring

    Returns:
        List of TextContent with engagement scores and feedback
    """
    try:
        input_data = EngagementInput(**arguments)

        logger.info(
            "score_engagement started",
            extra={
                "tool": "score_engagement",
                "content_length": len(input_data.content),
                "platform": input_data.platform.value,
            }
        )

        # Score each dimension
        hook_score, hook_feedback = _score_hook(input_data.content)
        flow_score, flow_feedback = _score_flow(input_data.content)
        takeaway_score, takeaway_feedback = _score_takeaways(input_data.content)
        headline_score, headline_feedback = _score_headline(input_data.title)
        structure_score, structure_feedback = _score_structure(input_data.content)

        # Build scores object
        scores = EngagementScores(
            hook_score=hook_score,
            flow_score=flow_score,
            takeaway_score=takeaway_score,
            headline_score=headline_score,
            structure_score=structure_score,
        )

        # Calculate overall score (weighted average)
        overall = int(
            hook_score * 0.25 +  # Hook is critical
            flow_score * 0.20 +
            takeaway_score * 0.25 +  # Value is critical
            headline_score * 0.15 +
            structure_score * 0.15
        )

        # Get platform fit
        platform_fit = _calculate_platform_fit(input_data.content, input_data.platform, scores)

        # Compile strengths and improvements
        strengths = _compile_strengths(
            hook_feedback, flow_feedback, takeaway_feedback,
            headline_feedback, structure_feedback, scores
        )
        improvements = _compile_improvements(
            hook_feedback, flow_feedback, takeaway_feedback,
            headline_feedback, structure_feedback, scores
        )

        # Build output
        output = EngagementOutput(
            overall_score=overall,
            scores=scores,
            strengths=strengths,
            improvements=improvements,
            platform_fit=platform_fit,
        )

        logger.info(
            "score_engagement completed",
            extra={
                "tool": "score_engagement",
                "overall_score": overall,
                "platform": input_data.platform.value,
            }
        )

        return [TextContent(type="text", text=output.model_dump_json(indent=2))]

    except ValidationError as e:
        return handle_mcp_error(e, tool_name="score_engagement")
    except Exception as e:
        return handle_mcp_error(e, tool_name="score_engagement")
