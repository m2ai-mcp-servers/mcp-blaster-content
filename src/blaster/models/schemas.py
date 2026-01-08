"""Pydantic schemas for blaster MCP tools.

Defines input/output schemas for all content structuring tools.
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class ContentType(str, Enum):
    """Type of content to generate."""
    BLOG_POST = "blog_post"
    TUTORIAL = "tutorial"
    LISTICLE = "listicle"
    HOW_TO = "how_to"
    OPINION = "opinion"
    CASE_STUDY = "case_study"
    TECHNICAL = "technical"


class AudienceLevel(str, Enum):
    """Target audience expertise level."""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class Platform(str, Enum):
    """Target publishing platform."""
    LINKEDIN = "linkedin"
    MEDIUM = "medium"
    DEV_TO = "dev_to"
    TWITTER = "twitter"
    GENERIC = "generic"


class Section(BaseModel):
    """A section in an article outline."""
    title: str = Field(..., description="Section heading")
    description: str = Field(..., description="Brief description of section content")
    key_points: list[str] = Field(
        default_factory=list,
        description="Key points to cover in this section"
    )
    word_count_target: int = Field(
        default=200,
        description="Target word count for this section",
        ge=50,
        le=2000
    )


# ============ generate_outline Tool Schemas ============

class OutlineInput(BaseModel):
    """Input schema for generate_outline tool."""
    topic: str = Field(
        ...,
        description="The main topic or title for the article",
        min_length=3,
        max_length=500
    )
    key_points: list[str] = Field(
        default_factory=list,
        description="Key points or ideas to include in the article",
        max_length=20
    )
    audience: AudienceLevel = Field(
        default=AudienceLevel.INTERMEDIATE,
        description="Target audience expertise level"
    )
    content_type: ContentType = Field(
        default=ContentType.BLOG_POST,
        description="Type of content to create"
    )
    target_length: int = Field(
        default=1500,
        description="Target word count for the entire article",
        ge=300,
        le=10000
    )


class OutlineOutput(BaseModel):
    """Output schema for generate_outline tool."""
    title: str = Field(..., description="Suggested article title")
    hook: str = Field(..., description="Opening hook or introduction angle")
    sections: list[Section] = Field(..., description="Ordered list of sections")
    conclusion_points: list[str] = Field(
        ...,
        description="Key points to cover in conclusion"
    )
    estimated_word_count: int = Field(
        ...,
        description="Estimated total word count"
    )
    content_type: ContentType = Field(..., description="Content type used")
    audience: AudienceLevel = Field(..., description="Target audience")


# ============ expand_section Tool Schemas ============

class ExpandSectionInput(BaseModel):
    """Input schema for expand_section tool."""
    title: str = Field(
        ...,
        description="Section title/heading",
        min_length=2,
        max_length=200
    )
    description: str = Field(
        ...,
        description="Brief description or outline of what the section should cover",
        min_length=10,
        max_length=2000
    )
    context: str = Field(
        default="",
        description="Additional context about the article or previous sections",
        max_length=5000
    )
    tone: str = Field(
        default="professional",
        description="Writing tone (professional, casual, technical, conversational)",
        max_length=50
    )
    target_words: int = Field(
        default=300,
        description="Target word count for expansion",
        ge=50,
        le=2000
    )


class ExpandSectionOutput(BaseModel):
    """Output schema for expand_section tool."""
    title: str = Field(..., description="Section title")
    content: str = Field(..., description="Expanded section content")
    word_count: int = Field(..., description="Actual word count")
    suggestions: list[str] = Field(
        default_factory=list,
        description="Suggestions for further improvement"
    )


# ============ check_completeness Tool Schemas ============

class SectionIssue(BaseModel):
    """Issue found in a section during completeness check."""
    section_title: str = Field(..., description="Title of the section with issue")
    issue_type: str = Field(
        ...,
        description="Type of issue (thin_content, missing_examples, unclear_transition, etc.)"
    )
    description: str = Field(..., description="Description of the issue")
    suggestion: str = Field(..., description="Suggestion for fixing the issue")
    severity: str = Field(
        default="medium",
        description="Issue severity (low, medium, high)"
    )


class CompletenessInput(BaseModel):
    """Input schema for check_completeness tool."""
    content: str = Field(
        ...,
        description="The full article content to check",
        min_length=100
    )
    outline: Optional[OutlineOutput] = Field(
        default=None,
        description="Original outline to compare against (optional)"
    )


class CompletenessOutput(BaseModel):
    """Output schema for check_completeness tool."""
    is_complete: bool = Field(
        ...,
        description="Whether the content meets completeness standards"
    )
    completeness_score: int = Field(
        ...,
        description="Completeness score from 0-100",
        ge=0,
        le=100
    )
    issues: list[SectionIssue] = Field(
        default_factory=list,
        description="List of issues found"
    )
    missing_elements: list[str] = Field(
        default_factory=list,
        description="Elements from outline that are missing"
    )
    summary: str = Field(..., description="Summary of completeness check")


# ============ score_engagement Tool Schemas ============

class EngagementScores(BaseModel):
    """Detailed engagement scores."""
    hook_score: int = Field(
        ...,
        description="Opening hook effectiveness (0-100)",
        ge=0,
        le=100
    )
    flow_score: int = Field(
        ...,
        description="Content flow and readability (0-100)",
        ge=0,
        le=100
    )
    takeaway_score: int = Field(
        ...,
        description="Value and actionable takeaways (0-100)",
        ge=0,
        le=100
    )
    headline_score: int = Field(
        ...,
        description="Headline/title effectiveness (0-100)",
        ge=0,
        le=100
    )
    structure_score: int = Field(
        ...,
        description="Overall structure and formatting (0-100)",
        ge=0,
        le=100
    )


class EngagementInput(BaseModel):
    """Input schema for score_engagement tool."""
    content: str = Field(
        ...,
        description="The article content to score",
        min_length=100
    )
    platform: Platform = Field(
        default=Platform.GENERIC,
        description="Target platform for engagement optimization"
    )
    title: str = Field(
        default="",
        description="Article title/headline (for scoring)",
        max_length=300
    )


class EngagementOutput(BaseModel):
    """Output schema for score_engagement tool."""
    overall_score: int = Field(
        ...,
        description="Overall engagement score (0-100)",
        ge=0,
        le=100
    )
    scores: EngagementScores = Field(..., description="Detailed scores breakdown")
    strengths: list[str] = Field(
        default_factory=list,
        description="Content strengths"
    )
    improvements: list[str] = Field(
        default_factory=list,
        description="Suggested improvements"
    )
    platform_fit: str = Field(
        ...,
        description="How well content fits the target platform"
    )


# ============ format_for_platform Tool Schemas ============

class FormatInput(BaseModel):
    """Input schema for format_for_platform tool."""
    content: str = Field(
        ...,
        description="The article content to format",
        min_length=50
    )
    platform: Platform = Field(
        ...,
        description="Target platform for formatting"
    )
    title: str = Field(
        default="",
        description="Article title",
        max_length=300
    )
    include_hashtags: bool = Field(
        default=True,
        description="Whether to include relevant hashtags"
    )


class FormatOutput(BaseModel):
    """Output schema for format_for_platform tool."""
    formatted_content: str = Field(
        ...,
        description="Content formatted for the target platform"
    )
    platform: Platform = Field(..., description="Target platform")
    hashtags: list[str] = Field(
        default_factory=list,
        description="Suggested hashtags"
    )
    character_count: int = Field(
        ...,
        description="Total character count"
    )
    word_count: int = Field(
        ...,
        description="Total word count"
    )
    platform_notes: list[str] = Field(
        default_factory=list,
        description="Platform-specific notes and tips"
    )
    truncated: bool = Field(
        default=False,
        description="Whether content was truncated for platform limits"
    )
