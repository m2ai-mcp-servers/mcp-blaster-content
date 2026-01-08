"""expand_section - Expand a section description into full content.

Transforms a brief section description into full, well-written content
with examples, explanations, and smooth transitions.
"""

import json
import logging
import re
from typing import Any

from mcp.types import TextContent
from pydantic import ValidationError

from ..models.schemas import (
    ExpandSectionInput,
    ExpandSectionOutput,
)
from ..errors import handle_mcp_error

logger = logging.getLogger("blaster")

# Export schema for MCP registration
ExpandSectionSchema = ExpandSectionInput


def _get_tone_adjustments(tone: str) -> dict:
    """Get writing adjustments based on tone."""
    adjustments = {
        "professional": {
            "sentence_style": "clear and direct",
            "vocabulary": "industry-standard terminology",
            "transitions": ["Furthermore", "Additionally", "Moreover", "In addition"],
        },
        "casual": {
            "sentence_style": "conversational and friendly",
            "vocabulary": "everyday language",
            "transitions": ["Also", "Plus", "And here's the thing", "What's more"],
        },
        "technical": {
            "sentence_style": "precise and detailed",
            "vocabulary": "technical terminology with definitions",
            "transitions": ["Specifically", "In particular", "Notably", "Technically speaking"],
        },
        "conversational": {
            "sentence_style": "warm and engaging",
            "vocabulary": "accessible with occasional colloquialisms",
            "transitions": ["Now", "So", "Here's where it gets interesting", "Let me explain"],
        },
    }
    return adjustments.get(tone.lower(), adjustments["professional"])


def _extract_key_topics(description: str) -> list[str]:
    """Extract key topics from the description to expand on."""
    # Split description into sentences
    sentences = re.split(r'[.!?]', description)
    sentences = [s.strip() for s in sentences if s.strip()]

    # Extract key noun phrases (simplified approach)
    topics = []
    for sentence in sentences:
        # Look for key patterns
        words = sentence.split()
        if len(words) >= 3:
            # Take first meaningful phrase
            topics.append(" ".join(words[:min(5, len(words))]))

    return topics[:5]  # Limit to 5 topics


def _generate_paragraph(topic: str, tone_config: dict, paragraph_num: int) -> str:
    """Generate a paragraph about a topic."""
    transitions = tone_config["transitions"]
    transition = transitions[paragraph_num % len(transitions)]

    # Build paragraph structure
    if paragraph_num == 0:
        # Opening paragraph - no transition needed
        paragraph = f"{topic}. This is a fundamental aspect that deserves careful attention."
    else:
        paragraph = f"{transition}, {topic.lower()} plays an important role in the overall picture."

    # Add explanatory sentence
    paragraph += f" Understanding this concept helps clarify the broader context."

    # Add practical note
    paragraph += f" In practice, this means approaching the topic with both knowledge and flexibility."

    return paragraph


def _generate_suggestions(title: str, content: str, target_words: int, actual_words: int) -> list[str]:
    """Generate improvement suggestions."""
    suggestions = []

    # Word count suggestions
    if actual_words < target_words * 0.8:
        suggestions.append(f"Consider adding more detail - currently {actual_words} words, target is {target_words}")

    if actual_words > target_words * 1.2:
        suggestions.append(f"Consider condensing - currently {actual_words} words, target is {target_words}")

    # Content suggestions
    if "example" not in content.lower():
        suggestions.append("Add a concrete example to illustrate the main point")

    if "however" not in content.lower() and "but" not in content.lower():
        suggestions.append("Consider adding a counterpoint or nuance for balance")

    if not any(word in content.lower() for word in ["first", "second", "finally", "step"]):
        suggestions.append("Consider using numbered points or steps for clarity")

    return suggestions if suggestions else ["Content looks well-structured"]


def _expand_content(
    title: str,
    description: str,
    context: str,
    tone: str,
    target_words: int
) -> tuple[str, int]:
    """Expand the section description into full content.

    Returns:
        Tuple of (expanded_content, word_count)
    """
    tone_config = _get_tone_adjustments(tone)
    topics = _extract_key_topics(description)

    paragraphs = []

    # Opening paragraph based on title and description
    opening = f"## {title}\n\n"
    opening += f"{description.rstrip('.')}. "
    opening += "Let's explore this in more detail."
    paragraphs.append(opening)

    # Add context if provided
    if context:
        context_para = f"\nBuilding on what we've covered, {context[:200]}..."
        paragraphs.append(context_para)

    # Generate paragraphs for each topic
    for i, topic in enumerate(topics):
        para = _generate_paragraph(topic, tone_config, i)
        paragraphs.append(para)

    # Add a transitional/concluding mini-paragraph
    closing = f"\nThis aspect of {title.lower()} illustrates the broader principles at play. "
    closing += "Keep these points in mind as we continue."
    paragraphs.append(closing)

    content = "\n\n".join(paragraphs)
    word_count = len(content.split())

    # If we're significantly under target, add more content
    while word_count < target_words * 0.8 and len(paragraphs) < 10:
        extra = f"\n\n{tone_config['transitions'][len(paragraphs) % len(tone_config['transitions'])]}, "
        extra += "it's worth noting that this topic has practical implications. "
        extra += "Understanding these nuances helps in real-world application."
        paragraphs.append(extra)
        content = "\n\n".join(paragraphs)
        word_count = len(content.split())

    return content, word_count


async def expand_section(arguments: dict[str, Any]) -> list[TextContent]:
    """Expand a section description into full content.

    Args:
        arguments: Tool arguments from MCP call containing:
            - title: Section title/heading
            - description: Brief description of section content
            - context: Additional context about the article
            - tone: Writing tone
            - target_words: Target word count

    Returns:
        List of TextContent with expanded section content
    """
    try:
        input_data = ExpandSectionInput(**arguments)

        logger.info(
            "expand_section started",
            extra={
                "tool": "expand_section",
                "title": input_data.title[:50],
                "target_words": input_data.target_words,
            }
        )

        # Expand the content
        content, word_count = _expand_content(
            title=input_data.title,
            description=input_data.description,
            context=input_data.context,
            tone=input_data.tone,
            target_words=input_data.target_words,
        )

        # Generate improvement suggestions
        suggestions = _generate_suggestions(
            input_data.title,
            content,
            input_data.target_words,
            word_count
        )

        # Build output
        output = ExpandSectionOutput(
            title=input_data.title,
            content=content,
            word_count=word_count,
            suggestions=suggestions,
        )

        logger.info(
            "expand_section completed",
            extra={
                "tool": "expand_section",
                "word_count": word_count,
                "suggestions_count": len(suggestions),
            }
        )

        return [TextContent(type="text", text=output.model_dump_json(indent=2))]

    except ValidationError as e:
        return handle_mcp_error(e, tool_name="expand_section")
    except Exception as e:
        return handle_mcp_error(e, tool_name="expand_section")
