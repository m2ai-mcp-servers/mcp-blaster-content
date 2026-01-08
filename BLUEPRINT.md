# Blaster - Content Quality Agent Blueprint

## Project Overview

**Name**: Blaster
**Type**: Python MCP Server (Teletran1 module)
**Purpose**: Collaborative content structuring agent that transforms sparse user input into full, engaging articles
**Development Method**: Built using ralph-loop autonomous development
**Repository**: https://github.com/MatthewSnow2/blaster
**Local Path**: /home/ubuntu/projects/mcp/blaster

### How It Works
```
You → Claude Desktop/Code → Blaster MCP tools → Structured content
```
- **Interface**: Claude Desktop or Claude Code (no separate UI)
- **Pattern**: You collaborate WITH Claude, Blaster provides structure tools
- **Access**: Configure in Claude Desktop/Code MCP settings
- **Ecosystem**: Same pattern as Perceptor, Idea Triage

---

## Architecture

### Language: Python
- Aligns with Anthropic MCP Engineer role positioning
- Matches Idea Triage module (ecosystem consistency)
- Portfolio depth > breadth

### SDK: Standard MCP SDK
- Proven in production
- Better error handling patterns
- Matches GRIMLOCK-generated conventions

---

## Project Structure

```
blaster/
├── pyproject.toml
├── README.md
├── CLAUDE.md
├── BLUEPRINT.md
├── TOKEN_LOG.md
├── .env.example
├── src/blaster_mcp/
│   ├── __init__.py
│   ├── server.py              # MCP server entry point
│   ├── config.py              # Environment-based configuration
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── generate_outline.py
│   │   ├── expand_section.py
│   │   ├── check_completeness.py
│   │   ├── score_engagement.py
│   │   └── format_for_platform.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── content_service.py
│   │   └── scoring_service.py
│   ├── utils/
│   │   ├── __init__.py
│   │   └── logger.py
│   └── errors/
│       ├── __init__.py
│       └── error_handler.py
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_server.py
    └── test_tools/
```

---

## MCP Tools (5 Total)

| Tool | Purpose | Input | Output |
|------|---------|-------|--------|
| `generate_outline` | Topic → structured outline | topic, key_points, audience, type, length | Sections with suggested content |
| `expand_section` | Brief → full content | title, description, context, tone | Expanded content with examples |
| `check_completeness` | Flag thin sections | content, outline | Sections needing expansion |
| `score_engagement` | Quality scoring | content, platform | Hook/flow/takeaway scores (0-100) |
| `format_for_platform` | Platform optimization | content, platform | Formatted content with hashtags |

---

## Development Phases

### Phase 1: Foundation (Tools 1-2) ✅ COMPLETE
- [x] Project structure setup (pyproject.toml, directories)
- [x] MCP server boilerplate (server.py with list_tools/call_tool)
- [x] `generate_outline` tool with Pydantic schema
- [x] `expand_section` tool with Pydantic schema
- [x] Basic tests for both tools (29 tests passing)
- [x] TOKEN_LOG.md Phase 1 checkpoint

### Phase 2: Quality Layer (Tools 3-4) ✅ COMPLETE
- [x] `check_completeness` tool
- [x] `score_engagement` tool
- [x] Scoring algorithms (inline in tools)
- [x] Integration tests (23 new tests, 52 total passing)
- [x] TOKEN_LOG.md Phase 2 checkpoint

### Phase 3: Platform Optimization (Tool 5) ✅ COMPLETE
- [x] `format_for_platform` tool
- [x] Platform-specific templates (LinkedIn, Medium, Dev.to, Twitter, Generic)
- [x] End-to-end workflow test (15 new tests, 67 total passing)
- [x] TOKEN_LOG.md Phase 3 checkpoint

### Phase 4: Polish & Documentation ✅ COMPLETE
- [x] Comprehensive error handling (already in place from Phase 1)
- [x] Full test coverage (86% - exceeds 80% target)
- [x] README with setup and examples
- [x] Architecture documentation (in BLUEPRINT.md)
- [x] Final TOKEN_LOG.md summary

---

## Integration Points

### Teletran1 Ecosystem
```
Teletran1 (Orchestrator)
├── Perceptor (memory/context)
├── Sky-lynx (meta-learning)
├── Idea Triage (conversation intelligence)
├── Blaster (content structuring)  ← THIS PROJECT
└── Grimlock (task execution)
```

### Perceptor Integration
- Load project context when writing about projects
- Save article drafts as contexts for iteration

---

## Reference Patterns

- MCP SDK: `/home/ubuntu/projects/grimlock/output/test-python-mcp/`
- Error handling: `/home/ubuntu/projects/grimlock/output/test-python-mcp/src/test_python_mcp/errors/`
- Tool schemas: Pydantic models with Field descriptions

---

## Success Criteria

1. All 5 tools working in Claude Desktop
2. Tests passing with >80% coverage
3. README with setup, usage examples
4. TOKEN_LOG.md complete with build metrics
5. Portfolio-ready code quality
