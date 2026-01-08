"""format_for_platform - Format content for specific publishing platforms.

Optimizes content for LinkedIn, Medium, Dev.to, Twitter, or generic platforms
with appropriate formatting, hashtags, and character limits.
"""

import json
import logging
import re
from typing import Any

from mcp.types import TextContent
from pydantic import ValidationError

from ..models.schemas import (
    FormatInput,
    FormatOutput,
    Platform,
)
from ..errors import handle_mcp_error

logger = logging.getLogger("blaster")

# Export schema for MCP registration
FormatForPlatformSchema = FormatInput


# Platform-specific configurations
PLATFORM_CONFIG = {
    Platform.LINKEDIN: {
        "max_chars": 3000,
        "optimal_chars": (1200, 2000),
        "line_spacing": 2,
        "supports_markdown": False,
        "supports_emojis": True,
        "hashtag_position": "end",
        "max_hashtags": 5,
        "common_hashtags": ["#career", "#leadership", "#innovation", "#growth", "#success"],
    },
    Platform.MEDIUM: {
        "max_chars": None,  # No hard limit
        "optimal_chars": (5000, 8000),
        "line_spacing": 1,
        "supports_markdown": True,
        "supports_emojis": True,
        "hashtag_position": "tags",  # Medium uses tags, not inline hashtags
        "max_hashtags": 5,
        "common_hashtags": ["Technology", "Programming", "Self Improvement", "Productivity", "Writing"],
    },
    Platform.DEV_TO: {
        "max_chars": None,  # No hard limit
        "optimal_chars": (3000, 6000),
        "line_spacing": 1,
        "supports_markdown": True,
        "supports_emojis": True,
        "hashtag_position": "frontmatter",
        "max_hashtags": 4,
        "common_hashtags": ["webdev", "javascript", "programming", "beginners", "tutorial"],
    },
    Platform.TWITTER: {
        "max_chars": 280,
        "optimal_chars": (200, 280),
        "line_spacing": 1,
        "supports_markdown": False,
        "supports_emojis": True,
        "hashtag_position": "end",
        "max_hashtags": 3,
        "common_hashtags": ["#tech", "#coding", "#dev", "#ai", "#programming"],
    },
    Platform.GENERIC: {
        "max_chars": None,
        "optimal_chars": (1500, 5000),
        "line_spacing": 1,
        "supports_markdown": True,
        "supports_emojis": False,
        "hashtag_position": "none",
        "max_hashtags": 0,
        "common_hashtags": [],
    },
}


def _extract_keywords(content: str, title: str) -> list[str]:
    """Extract relevant keywords for hashtag generation."""
    # Combine title and content
    text = f"{title} {content}".lower()

    # Common tech/business keywords to look for
    keywords_map = {
        "ai": ["ai", "artificial intelligence", "machine learning", "ml", "deep learning"],
        "programming": ["programming", "coding", "code", "developer", "development"],
        "python": ["python"],
        "javascript": ["javascript", "js", "typescript", "ts", "node"],
        "react": ["react", "reactjs", "nextjs"],
        "cloud": ["cloud", "aws", "azure", "gcp", "kubernetes"],
        "devops": ["devops", "ci/cd", "docker", "deployment"],
        "data": ["data", "database", "sql", "analytics"],
        "career": ["career", "job", "interview", "resume"],
        "productivity": ["productivity", "efficiency", "workflow", "tools"],
        "startup": ["startup", "entrepreneur", "founder", "business"],
        "leadership": ["leadership", "management", "team", "mentor"],
        "learning": ["learning", "tutorial", "guide", "how to", "beginner"],
        "web": ["web", "website", "frontend", "backend", "fullstack"],
        "api": ["api", "rest", "graphql", "microservices"],
    }

    found_keywords = []
    for tag, patterns in keywords_map.items():
        if any(pattern in text for pattern in patterns):
            found_keywords.append(tag)

    return found_keywords[:10]


def _generate_hashtags(
    content: str,
    title: str,
    platform: Platform,
    max_hashtags: int
) -> list[str]:
    """Generate relevant hashtags for the content."""
    config = PLATFORM_CONFIG[platform]

    if config["max_hashtags"] == 0:
        return []

    keywords = _extract_keywords(content, title)

    # Map keywords to platform-appropriate hashtags
    hashtags = []
    for keyword in keywords:
        if platform == Platform.MEDIUM:
            # Medium uses title case tags without #
            hashtags.append(keyword.title())
        elif platform == Platform.DEV_TO:
            # Dev.to uses lowercase without #
            hashtags.append(keyword.lower())
        else:
            # LinkedIn, Twitter use # prefix
            hashtags.append(f"#{keyword}")

    # Add some common platform hashtags if we don't have enough
    common = config["common_hashtags"]
    while len(hashtags) < max_hashtags and common:
        tag = common.pop(0)
        if tag not in hashtags and tag.lstrip("#").lower() not in [h.lstrip("#").lower() for h in hashtags]:
            hashtags.append(tag)

    return hashtags[:max_hashtags]


def _format_for_linkedin(content: str, title: str, include_hashtags: bool) -> tuple[str, list[str], list[str]]:
    """Format content for LinkedIn."""
    config = PLATFORM_CONFIG[Platform.LINKEDIN]
    notes = []

    # Convert markdown headers to bold text with line breaks
    formatted = content

    # Remove markdown headers (## or ###) and make text bold-like with caps or emphasis
    formatted = re.sub(r'^#{2,3}\s+(.+)$', r'\n\1\n', formatted, flags=re.MULTILINE)

    # Convert markdown bold to CAPS for emphasis (LinkedIn doesn't support markdown)
    formatted = re.sub(r'\*\*([^*]+)\*\*', r'\1', formatted)
    formatted = re.sub(r'__([^_]+)__', r'\1', formatted)

    # Remove markdown italic
    formatted = re.sub(r'\*([^*]+)\*', r'\1', formatted)
    formatted = re.sub(r'_([^_]+)_', r'\1', formatted)

    # Keep bullet points as they work in LinkedIn
    formatted = re.sub(r'^\s*[-*]\s+', '• ', formatted, flags=re.MULTILINE)

    # Add extra line spacing for readability
    paragraphs = formatted.split('\n\n')
    formatted = '\n\n'.join(p.strip() for p in paragraphs if p.strip())

    # Add title if provided
    if title:
        formatted = f"{title}\n\n{formatted}"

    # Generate hashtags
    hashtags = []
    if include_hashtags:
        hashtags = _generate_hashtags(content, title, Platform.LINKEDIN, config["max_hashtags"])

        # Add hashtags at the end
        if hashtags:
            formatted = f"{formatted}\n\n{' '.join(hashtags)}"

    # Check character limit
    if len(formatted) > config["max_chars"]:
        notes.append(f"Content exceeds {config['max_chars']} character limit - consider condensing")
    elif len(formatted) < config["optimal_chars"][0]:
        notes.append(f"Content is shorter than optimal ({config['optimal_chars'][0]}+ chars recommended)")

    notes.append("Use line breaks liberally for better mobile readability")
    notes.append("Consider adding a hook question in the first line")

    return formatted, hashtags, notes


def _format_for_medium(content: str, title: str, include_hashtags: bool) -> tuple[str, list[str], list[str]]:
    """Format content for Medium."""
    config = PLATFORM_CONFIG[Platform.MEDIUM]
    notes = []

    formatted = content

    # Medium supports full markdown, so keep it
    # Just ensure proper heading hierarchy
    # Replace any # with ## (Medium uses # for title only)
    formatted = re.sub(r'^#\s+(.+)$', r'## \1', formatted, flags=re.MULTILINE)

    # Add title as main heading if provided
    if title:
        formatted = f"# {title}\n\n{formatted}"

    # Generate tags (Medium calls them tags, not hashtags)
    hashtags = []
    if include_hashtags:
        hashtags = _generate_hashtags(content, title, Platform.MEDIUM, config["max_hashtags"])

    char_count = len(formatted)
    if char_count < config["optimal_chars"][0]:
        notes.append(f"Consider expanding content ({config['optimal_chars'][0]}+ chars for better engagement)")
    elif char_count > config["optimal_chars"][1]:
        notes.append("Consider breaking into a series for very long content")

    notes.append("Add a compelling subtitle for the article")
    notes.append("Include a featured image at the top")
    notes.append(f"Tags to add: {', '.join(hashtags)}" if hashtags else "Consider adding relevant tags")

    return formatted, hashtags, notes


def _format_for_devto(content: str, title: str, include_hashtags: bool) -> tuple[str, list[str], list[str]]:
    """Format content for Dev.to."""
    config = PLATFORM_CONFIG[Platform.DEV_TO]
    notes = []

    formatted = content

    # Generate tags
    hashtags = []
    if include_hashtags:
        hashtags = _generate_hashtags(content, title, Platform.DEV_TO, config["max_hashtags"])

    # Add frontmatter
    frontmatter = "---\n"
    if title:
        frontmatter += f'title: "{title}"\n'
    frontmatter += "published: false\n"
    if hashtags:
        frontmatter += f"tags: {', '.join(hashtags)}\n"
    frontmatter += "---\n\n"

    formatted = frontmatter + formatted

    notes.append("Set 'published: true' when ready to publish")
    notes.append("Add a cover image with 'cover_image: URL'")
    notes.append("Consider adding a canonical_url if cross-posting")

    return formatted, hashtags, notes


def _format_for_twitter(content: str, title: str, include_hashtags: bool) -> tuple[str, list[str], list[str]]:
    """Format content for Twitter/X."""
    config = PLATFORM_CONFIG[Platform.TWITTER]
    notes = []
    truncated = False

    # Twitter needs extreme brevity
    formatted = content

    # Remove all markdown
    formatted = re.sub(r'#{1,6}\s+', '', formatted)
    formatted = re.sub(r'\*\*([^*]+)\*\*', r'\1', formatted)
    formatted = re.sub(r'\*([^*]+)\*', r'\1', formatted)
    formatted = re.sub(r'^\s*[-*]\s+', '• ', formatted, flags=re.MULTILINE)

    # Collapse to single paragraph
    formatted = ' '.join(formatted.split())

    # Generate hashtags
    hashtags = []
    if include_hashtags:
        hashtags = _generate_hashtags(content, title, Platform.TWITTER, config["max_hashtags"])
        hashtag_text = ' ' + ' '.join(hashtags) if hashtags else ''
    else:
        hashtag_text = ''

    # Calculate available space
    max_content_len = config["max_chars"] - len(hashtag_text)

    if len(formatted) > max_content_len:
        # Truncate with ellipsis
        formatted = formatted[:max_content_len - 3].rsplit(' ', 1)[0] + '...'
        truncated = True
        notes.append("Content was truncated to fit character limit")

    formatted = formatted + hashtag_text

    notes.append("Consider creating a thread for longer content")
    notes.append("Add an image or video for better engagement")

    return formatted.strip(), hashtags, notes, truncated


def _format_for_generic(content: str, title: str) -> tuple[str, list[str], list[str]]:
    """Format content for generic use."""
    notes = []

    formatted = content

    if title:
        # Ensure title is a proper heading
        if not formatted.startswith('#'):
            formatted = f"# {title}\n\n{formatted}"

    notes.append("Content formatted with standard markdown")
    notes.append("Adapt formatting for your specific platform")

    return formatted, [], notes


async def format_for_platform(arguments: dict[str, Any]) -> list[TextContent]:
    """Format content for a specific publishing platform.

    Args:
        arguments: Tool arguments from MCP call containing:
            - content: The article content to format
            - platform: Target platform (linkedin, medium, dev_to, twitter, generic)
            - title: Article title
            - include_hashtags: Whether to include hashtags

    Returns:
        List of TextContent with formatted content and metadata
    """
    try:
        input_data = FormatInput(**arguments)

        logger.info(
            "format_for_platform started",
            extra={
                "tool": "format_for_platform",
                "platform": input_data.platform.value,
                "content_length": len(input_data.content),
            }
        )

        truncated = False

        # Format based on platform
        match input_data.platform:
            case Platform.LINKEDIN:
                formatted, hashtags, notes = _format_for_linkedin(
                    input_data.content,
                    input_data.title,
                    input_data.include_hashtags
                )
            case Platform.MEDIUM:
                formatted, hashtags, notes = _format_for_medium(
                    input_data.content,
                    input_data.title,
                    input_data.include_hashtags
                )
            case Platform.DEV_TO:
                formatted, hashtags, notes = _format_for_devto(
                    input_data.content,
                    input_data.title,
                    input_data.include_hashtags
                )
            case Platform.TWITTER:
                formatted, hashtags, notes, truncated = _format_for_twitter(
                    input_data.content,
                    input_data.title,
                    input_data.include_hashtags
                )
            case Platform.GENERIC:
                formatted, hashtags, notes = _format_for_generic(
                    input_data.content,
                    input_data.title
                )
            case _:
                formatted, hashtags, notes = _format_for_generic(
                    input_data.content,
                    input_data.title
                )

        # Build output
        output = FormatOutput(
            formatted_content=formatted,
            platform=input_data.platform,
            hashtags=hashtags,
            character_count=len(formatted),
            word_count=len(formatted.split()),
            platform_notes=notes,
            truncated=truncated,
        )

        logger.info(
            "format_for_platform completed",
            extra={
                "tool": "format_for_platform",
                "platform": input_data.platform.value,
                "char_count": len(formatted),
                "truncated": truncated,
            }
        )

        return [TextContent(type="text", text=output.model_dump_json(indent=2))]

    except ValidationError as e:
        return handle_mcp_error(e, tool_name="format_for_platform")
    except Exception as e:
        return handle_mcp_error(e, tool_name="format_for_platform")
