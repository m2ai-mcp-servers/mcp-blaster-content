"""check_completeness - Check content for completeness and thin sections.

Analyzes article content to identify sections that need more depth,
missing elements from the outline, and overall completeness.
"""

import json
import logging
import re
from typing import Any, Optional

from mcp.types import TextContent
from pydantic import ValidationError

from ..models.schemas import (
    CompletenessInput,
    CompletenessOutput,
    SectionIssue,
    OutlineOutput,
)
from ..errors import handle_mcp_error

logger = logging.getLogger("blaster")

# Export schema for MCP registration
CheckCompletenessSchema = CompletenessInput

# Thresholds for analysis
MIN_SECTION_WORDS = 50
MIN_INTRO_WORDS = 75
MIN_CONCLUSION_WORDS = 50
THIN_SECTION_THRESHOLD = 100


def _extract_sections(content: str) -> list[dict]:
    """Extract sections from content based on headers.

    Returns list of dicts with title, content, word_count.
    """
    sections = []

    # Match markdown headers (## or ###)
    header_pattern = r'^(#{2,3})\s+(.+?)$'
    lines = content.split('\n')

    current_section = None
    current_content = []

    for line in lines:
        match = re.match(header_pattern, line)
        if match:
            # Save previous section if exists
            if current_section:
                section_text = '\n'.join(current_content).strip()
                sections.append({
                    'title': current_section,
                    'content': section_text,
                    'word_count': len(section_text.split()),
                })

            current_section = match.group(2).strip()
            current_content = []
        else:
            current_content.append(line)

    # Don't forget the last section
    if current_section:
        section_text = '\n'.join(current_content).strip()
        sections.append({
            'title': current_section,
            'content': section_text,
            'word_count': len(section_text.split()),
        })

    # If no sections found, treat entire content as one section
    if not sections:
        sections.append({
            'title': 'Main Content',
            'content': content,
            'word_count': len(content.split()),
        })

    return sections


def _check_for_thin_sections(sections: list[dict]) -> list[SectionIssue]:
    """Check for sections that are too thin on content."""
    issues = []

    for section in sections:
        title_lower = section['title'].lower()

        # Determine appropriate threshold based on section type
        if 'introduction' in title_lower or 'intro' in title_lower:
            threshold = MIN_INTRO_WORDS
        elif 'conclusion' in title_lower:
            threshold = MIN_CONCLUSION_WORDS
        else:
            threshold = THIN_SECTION_THRESHOLD

        if section['word_count'] < threshold:
            severity = 'high' if section['word_count'] < threshold * 0.5 else 'medium'
            issues.append(SectionIssue(
                section_title=section['title'],
                issue_type='thin_content',
                description=f"Section has only {section['word_count']} words (minimum recommended: {threshold})",
                suggestion=f"Add more depth, examples, or explanations to reach at least {threshold} words",
                severity=severity,
            ))

    return issues


def _check_for_missing_examples(sections: list[dict]) -> list[SectionIssue]:
    """Check for sections that could benefit from examples."""
    issues = []
    example_indicators = ['example', 'for instance', 'e.g.', 'such as', 'consider', 'imagine']

    for section in sections:
        content_lower = section['content'].lower()
        title_lower = section['title'].lower()

        # Skip intro/conclusion - they don't necessarily need examples
        if any(skip in title_lower for skip in ['introduction', 'conclusion', 'summary']):
            continue

        # Check if section has substantial content but no examples
        if section['word_count'] > MIN_SECTION_WORDS:
            has_example = any(indicator in content_lower for indicator in example_indicators)

            if not has_example:
                issues.append(SectionIssue(
                    section_title=section['title'],
                    issue_type='missing_examples',
                    description="Section lacks concrete examples to illustrate concepts",
                    suggestion="Add a real-world example, case study, or 'for instance' illustration",
                    severity='low',
                ))

    return issues


def _check_transitions(sections: list[dict]) -> list[SectionIssue]:
    """Check for poor transitions between sections."""
    issues = []
    transition_words = [
        'however', 'therefore', 'furthermore', 'additionally', 'moreover',
        'meanwhile', 'consequently', 'as a result', 'in contrast', 'similarly',
        'next', 'now', 'first', 'second', 'finally', 'building on'
    ]

    for i, section in enumerate(sections[1:], 1):  # Skip first section
        content_lower = section['content'].lower()

        # Check first 100 characters for transition words
        first_part = content_lower[:200]
        has_transition = any(word in first_part for word in transition_words)

        if not has_transition and section['word_count'] > MIN_SECTION_WORDS:
            issues.append(SectionIssue(
                section_title=section['title'],
                issue_type='unclear_transition',
                description="Section starts abruptly without connecting to previous content",
                suggestion="Add a transition phrase or sentence connecting to the previous section",
                severity='low',
            ))

    return issues


def _check_against_outline(
    sections: list[dict],
    outline: Optional[OutlineOutput]
) -> list[str]:
    """Check if content covers all outline sections."""
    missing = []

    if not outline:
        return missing

    content_titles = [s['title'].lower() for s in sections]

    for outline_section in outline.sections:
        outline_title = outline_section.title.lower()

        # Check if any content section matches (fuzzy match)
        found = False
        for content_title in content_titles:
            if outline_title in content_title or content_title in outline_title:
                found = True
                break

            # Check for keyword overlap
            outline_words = set(outline_title.split())
            content_words = set(content_title.split())
            if len(outline_words & content_words) >= 1:
                found = True
                break

        if not found:
            missing.append(f"'{outline_section.title}' from outline not found in content")

    return missing


def _calculate_completeness_score(
    sections: list[dict],
    issues: list[SectionIssue],
    missing: list[str]
) -> int:
    """Calculate overall completeness score (0-100)."""
    score = 100

    # Deduct for thin sections
    thin_issues = [i for i in issues if i.issue_type == 'thin_content']
    for issue in thin_issues:
        if issue.severity == 'high':
            score -= 15
        else:
            score -= 8

    # Deduct for missing examples (minor)
    example_issues = [i for i in issues if i.issue_type == 'missing_examples']
    score -= len(example_issues) * 3

    # Deduct for transition issues (minor)
    transition_issues = [i for i in issues if i.issue_type == 'unclear_transition']
    score -= len(transition_issues) * 2

    # Deduct for missing outline sections
    score -= len(missing) * 10

    # Bonus for having substantial content
    total_words = sum(s['word_count'] for s in sections)
    if total_words > 1000:
        score += 5
    if total_words > 2000:
        score += 5

    return max(0, min(100, score))


def _generate_summary(
    score: int,
    issues: list[SectionIssue],
    missing: list[str]
) -> str:
    """Generate a human-readable summary."""
    if score >= 90:
        summary = "Content is comprehensive and well-developed."
    elif score >= 70:
        summary = "Content is good but has some areas that could be improved."
    elif score >= 50:
        summary = "Content needs significant expansion in several areas."
    else:
        summary = "Content requires substantial work to meet completeness standards."

    if issues:
        high_priority = [i for i in issues if i.severity == 'high']
        if high_priority:
            summary += f" {len(high_priority)} high-priority issue(s) found."

    if missing:
        summary += f" {len(missing)} section(s) from outline are missing."

    return summary


async def check_completeness(arguments: dict[str, Any]) -> list[TextContent]:
    """Check content for completeness and identify thin sections.

    Args:
        arguments: Tool arguments from MCP call containing:
            - content: The full article content to check
            - outline: Optional original outline to compare against

    Returns:
        List of TextContent with completeness analysis
    """
    try:
        input_data = CompletenessInput(**arguments)

        logger.info(
            "check_completeness started",
            extra={
                "tool": "check_completeness",
                "content_length": len(input_data.content),
                "has_outline": input_data.outline is not None,
            }
        )

        # Extract sections from content
        sections = _extract_sections(input_data.content)

        # Run all checks
        issues = []
        issues.extend(_check_for_thin_sections(sections))
        issues.extend(_check_for_missing_examples(sections))
        issues.extend(_check_transitions(sections))

        # Check against outline if provided
        missing = _check_against_outline(sections, input_data.outline)

        # Calculate score
        score = _calculate_completeness_score(sections, issues, missing)

        # Generate summary
        summary = _generate_summary(score, issues, missing)

        # Build output
        output = CompletenessOutput(
            is_complete=score >= 70 and not any(i.severity == 'high' for i in issues),
            completeness_score=score,
            issues=issues,
            missing_elements=missing,
            summary=summary,
        )

        logger.info(
            "check_completeness completed",
            extra={
                "tool": "check_completeness",
                "score": score,
                "issues_count": len(issues),
                "missing_count": len(missing),
            }
        )

        return [TextContent(type="text", text=output.model_dump_json(indent=2))]

    except ValidationError as e:
        return handle_mcp_error(e, tool_name="check_completeness")
    except Exception as e:
        return handle_mcp_error(e, tool_name="check_completeness")
