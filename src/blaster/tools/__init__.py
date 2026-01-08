"""Blaster MCP tools."""

from .generate_outline import generate_outline, GenerateOutlineSchema
from .expand_section import expand_section, ExpandSectionSchema
from .check_completeness import check_completeness, CheckCompletenessSchema
from .score_engagement import score_engagement, ScoreEngagementSchema
from .format_for_platform import format_for_platform, FormatForPlatformSchema

__all__ = [
    "generate_outline",
    "GenerateOutlineSchema",
    "expand_section",
    "ExpandSectionSchema",
    "check_completeness",
    "CheckCompletenessSchema",
    "score_engagement",
    "ScoreEngagementSchema",
    "format_for_platform",
    "FormatForPlatformSchema",
]
