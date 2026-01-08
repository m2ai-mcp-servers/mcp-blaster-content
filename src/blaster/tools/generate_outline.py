"""generate_outline - Generate structured article outline from a topic.

Transforms a topic and key points into a structured article outline
with sections, suggested content, and word count targets.
"""

import json
import logging
from typing import Any

from mcp.types import TextContent
from pydantic import ValidationError

from ..models.schemas import (
    OutlineInput,
    OutlineOutput,
    Section,
    ContentType,
    AudienceLevel,
)
from ..errors import handle_mcp_error

logger = logging.getLogger("blaster")

# Export schema for MCP registration
GenerateOutlineSchema = OutlineInput


def _get_section_templates(content_type: ContentType) -> list[dict]:
    """Get section templates based on content type."""
    templates = {
        ContentType.BLOG_POST: [
            {"title": "Introduction", "ratio": 0.15},
            {"title": "Background", "ratio": 0.15},
            {"title": "Main Points", "ratio": 0.40},
            {"title": "Practical Applications", "ratio": 0.20},
            {"title": "Conclusion", "ratio": 0.10},
        ],
        ContentType.TUTORIAL: [
            {"title": "Introduction", "ratio": 0.10},
            {"title": "Prerequisites", "ratio": 0.10},
            {"title": "Step-by-Step Guide", "ratio": 0.50},
            {"title": "Common Issues & Solutions", "ratio": 0.15},
            {"title": "Next Steps", "ratio": 0.10},
            {"title": "Conclusion", "ratio": 0.05},
        ],
        ContentType.LISTICLE: [
            {"title": "Introduction", "ratio": 0.10},
            {"title": "List Items", "ratio": 0.75},
            {"title": "Conclusion", "ratio": 0.15},
        ],
        ContentType.HOW_TO: [
            {"title": "Introduction", "ratio": 0.10},
            {"title": "What You'll Need", "ratio": 0.10},
            {"title": "Step-by-Step Instructions", "ratio": 0.55},
            {"title": "Tips & Best Practices", "ratio": 0.15},
            {"title": "Conclusion", "ratio": 0.10},
        ],
        ContentType.OPINION: [
            {"title": "Introduction", "ratio": 0.15},
            {"title": "My Perspective", "ratio": 0.25},
            {"title": "Supporting Arguments", "ratio": 0.30},
            {"title": "Counter-Arguments", "ratio": 0.15},
            {"title": "Conclusion", "ratio": 0.15},
        ],
        ContentType.CASE_STUDY: [
            {"title": "Introduction", "ratio": 0.10},
            {"title": "Background & Context", "ratio": 0.15},
            {"title": "The Challenge", "ratio": 0.15},
            {"title": "The Solution", "ratio": 0.25},
            {"title": "Results & Metrics", "ratio": 0.20},
            {"title": "Key Takeaways", "ratio": 0.15},
        ],
        ContentType.TECHNICAL: [
            {"title": "Introduction", "ratio": 0.10},
            {"title": "Technical Overview", "ratio": 0.20},
            {"title": "Implementation Details", "ratio": 0.35},
            {"title": "Code Examples", "ratio": 0.20},
            {"title": "Conclusion", "ratio": 0.15},
        ],
    }
    return templates.get(content_type, templates[ContentType.BLOG_POST])


def _generate_hook(topic: str, audience: AudienceLevel, content_type: ContentType) -> str:
    """Generate an opening hook based on topic and audience."""
    hook_templates = {
        AudienceLevel.BEGINNER: f"New to {topic}? You're in the right place. This guide breaks down everything you need to know.",
        AudienceLevel.INTERMEDIATE: f"Ready to level up your {topic} skills? Let's dive into practical strategies that work.",
        AudienceLevel.ADVANCED: f"For those already familiar with {topic}, here's how to push beyond the basics.",
        AudienceLevel.EXPERT: f"A deep dive into {topic} - exploring nuances that make the difference at scale.",
    }
    return hook_templates.get(audience, hook_templates[AudienceLevel.INTERMEDIATE])


def _distribute_key_points(key_points: list[str], sections: list[dict]) -> list[Section]:
    """Distribute key points across sections intelligently."""
    result = []

    # Filter out intro and conclusion for key point distribution
    content_sections = [s for s in sections if s["title"] not in ["Introduction", "Conclusion"]]

    # Distribute points evenly
    points_per_section = max(1, len(key_points) // max(1, len(content_sections)))
    remaining_points = list(key_points)

    for i, section_template in enumerate(sections):
        section_points = []

        if section_template["title"] == "Introduction":
            section_points = ["Set context for the topic", "Preview main points"]
        elif section_template["title"] == "Conclusion":
            section_points = ["Summarize key takeaways", "Call to action"]
        elif remaining_points:
            # Assign points to content sections
            section_points = remaining_points[:points_per_section]
            remaining_points = remaining_points[points_per_section:]

        # If we still have points left at the end, add them to the last content section
        if i == len(sections) - 2 and remaining_points:  # Second to last (before conclusion)
            section_points.extend(remaining_points)
            remaining_points = []

        result.append(Section(
            title=section_template["title"],
            description=f"Cover the {section_template['title'].lower()} aspects of the topic",
            key_points=section_points if section_points else [f"Discuss {section_template['title'].lower()}"],
            word_count_target=100  # Will be updated based on target length
        ))

    return result


def _calculate_word_counts(sections: list[Section], target_length: int, templates: list[dict]) -> list[Section]:
    """Calculate word count targets for each section based on ratios."""
    result = []
    for section, template in zip(sections, templates):
        word_target = int(target_length * template["ratio"])
        word_target = max(50, min(word_target, 2000))  # Clamp to valid range

        result.append(Section(
            title=section.title,
            description=section.description,
            key_points=section.key_points,
            word_count_target=word_target
        ))
    return result


def _generate_conclusion_points(topic: str, key_points: list[str]) -> list[str]:
    """Generate conclusion points from topic and key points."""
    conclusion_points = [
        f"Recap the main aspects of {topic}",
        "Highlight the most important takeaway",
    ]

    if key_points:
        conclusion_points.append(f"Reinforce: {key_points[0]}" if key_points else "")

    conclusion_points.append("Provide next steps or call to action")

    return [p for p in conclusion_points if p]


async def generate_outline(arguments: dict[str, Any]) -> list[TextContent]:
    """Generate a structured article outline from a topic.

    Args:
        arguments: Tool arguments from MCP call containing:
            - topic: Main topic for the article
            - key_points: Key points to include
            - audience: Target audience level
            - content_type: Type of content
            - target_length: Target word count

    Returns:
        List of TextContent with structured outline
    """
    try:
        input_data = OutlineInput(**arguments)

        logger.info(
            "generate_outline started",
            extra={
                "tool": "generate_outline",
                "topic": input_data.topic[:50],
                "content_type": input_data.content_type.value,
            }
        )

        # Get section templates based on content type
        templates = _get_section_templates(input_data.content_type)

        # Generate opening hook
        hook = _generate_hook(
            input_data.topic,
            input_data.audience,
            input_data.content_type
        )

        # Create sections with distributed key points
        sections = _distribute_key_points(input_data.key_points, templates)

        # Calculate word count targets
        sections = _calculate_word_counts(sections, input_data.target_length, templates)

        # Generate conclusion points
        conclusion_points = _generate_conclusion_points(
            input_data.topic,
            input_data.key_points
        )

        # Calculate estimated word count
        estimated_count = sum(s.word_count_target for s in sections)

        # Build output
        output = OutlineOutput(
            title=input_data.topic,
            hook=hook,
            sections=sections,
            conclusion_points=conclusion_points,
            estimated_word_count=estimated_count,
            content_type=input_data.content_type,
            audience=input_data.audience,
        )

        logger.info(
            "generate_outline completed",
            extra={
                "tool": "generate_outline",
                "sections_count": len(sections),
                "estimated_words": estimated_count,
            }
        )

        return [TextContent(type="text", text=output.model_dump_json(indent=2))]

    except ValidationError as e:
        return handle_mcp_error(e, tool_name="generate_outline")
    except Exception as e:
        return handle_mcp_error(e, tool_name="generate_outline")
