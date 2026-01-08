"""Pytest configuration for blaster tests."""

import pytest


@pytest.fixture
def sample_topic():
    """Sample topic for testing."""
    return "Building Effective AI Agents"


@pytest.fixture
def sample_key_points():
    """Sample key points for testing."""
    return [
        "Understanding agent architecture",
        "Tool design best practices",
        "Error handling strategies",
        "Testing and validation",
    ]


@pytest.fixture
def sample_section_description():
    """Sample section description for testing."""
    return "This section covers the fundamentals of agent architecture, including how agents process information, make decisions, and interact with tools."


@pytest.fixture
def sample_outline_input():
    """Sample outline input for testing."""
    return {
        "topic": "Building Effective AI Agents",
        "key_points": [
            "Understanding agent architecture",
            "Tool design best practices",
        ],
        "audience": "intermediate",
        "content_type": "tutorial",
        "target_length": 1500,
    }


@pytest.fixture
def sample_expand_input():
    """Sample expand section input for testing."""
    return {
        "title": "Agent Architecture Fundamentals",
        "description": "This section covers the fundamentals of agent architecture, including how agents process information.",
        "context": "We are building a tutorial about AI agents.",
        "tone": "professional",
        "target_words": 300,
    }
