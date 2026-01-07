# CLAUDE.md - Blaster Project

## Project Overview

**Name**: Blaster
**Type**: Python MCP Server (Teletran1 module)
**Purpose**: Collaborative content structuring agent
**Status**: Development (ralph-loop autonomous build)
**Repository**: https://github.com/MatthewSnow2/blaster
**Local Path**: /home/ubuntu/projects/mcp/blaster

## How It Works

```
You → Claude Desktop/Code → Blaster MCP tools → Structured content
```

- **Interface**: Claude Desktop or Claude Code (no separate UI needed)
- **Pattern**: Collaborative - you provide ideas, Blaster provides structure
- **Access**: Configure in Claude Desktop/Code MCP settings

## Architecture Decisions

### Language: Python (Standard MCP SDK)
- Aligns with Anthropic MCP Engineer role positioning
- Matches Teletran1 ecosystem (Idea Triage pattern)
- Portfolio depth over breadth

### Development Method: Ralph-Loop
- Autonomous iterative development
- Token tracking for community lessons learned post
- See BLUEPRINT.md for phases and checkboxes
- See TOKEN_LOG.md for usage tracking

## MCP Tools (5)

| Tool | Purpose |
|------|---------|
| `generate_outline` | Topic → structured article outline |
| `expand_section` | Brief description → full content |
| `check_completeness` | Flag thin/incomplete sections |
| `score_engagement` | Hook/flow/takeaway scoring |
| `format_for_platform` | LinkedIn/Medium/Dev.to optimization |

## Teletran1 Ecosystem

```
Teletran1 (Orchestrator)
├── Perceptor (memory/context)
├── Sky-lynx (meta-learning)
├── Idea Triage (conversation intelligence)
├── Blaster (content structuring)  ← THIS
└── Grimlock (task execution)
```

## Key Files

- `BLUEPRINT.md` - Development phases with checkboxes
- `TOKEN_LOG.md` - Token usage tracking during build
- `src/blaster_mcp/` - MCP server source code
- `tests/` - Test suite

## Reference Patterns

When implementing, follow patterns from:
- `/home/ubuntu/projects/grimlock/output/test-python-mcp/` - MCP server template
- `/home/ubuntu/projects/grimlock/output/test-python-mcp/src/test_python_mcp/errors/` - Error handling

## Development Notes

- Created: 2026-01-07
- Method: ralph-loop autonomous development
- Max iterations: 40
- Completion promise: BLASTER_COMPLETE
