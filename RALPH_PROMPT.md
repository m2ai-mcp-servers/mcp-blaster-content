# Blaster Ralph Prompt

Build Blaster - Python MCP Server for content structuring.

## Reference Files
- **BLUEPRINT**: /home/ubuntu/projects/mcp/blaster/BLUEPRINT.md
- **TOKEN_LOG**: /home/ubuntu/projects/mcp/blaster/TOKEN_LOG.md

## Patterns to Follow
- **MCP SDK**: /home/ubuntu/projects/grimlock/output/test-python-mcp/
- **Error handling**: /home/ubuntu/projects/grimlock/output/test-python-mcp/src/test_python_mcp/errors/
- **Tool schemas**: Pydantic models with Field descriptions

## Token Tracking
- Update TOKEN_LOG.md after completing each phase
- Log current iteration number, timestamp, and phase completed
- Note any errors or retries that occurred

## Phases

### Phase 1: Foundation
1. Create pyproject.toml with mcp>=1.0.0, httpx, pydantic>=2.0
2. Implement server.py with list_tools() and call_tool()
3. Implement generate_outline tool with Pydantic schema
4. Implement expand_section tool
5. Write tests for both tools
6. Update TOKEN_LOG.md with Phase 1 checkpoint

### Phase 2: Quality Layer
1. Implement check_completeness tool
2. Implement score_engagement tool
3. Create scoring algorithms in services/
4. Integration tests
5. Update TOKEN_LOG.md with Phase 2 checkpoint

### Phase 3: Platform Optimization
1. Implement format_for_platform tool
2. Add platform templates
3. End-to-end test
4. Update TOKEN_LOG.md with Phase 3 checkpoint

### Phase 4: Polish
1. Comprehensive error handling
2. Full test coverage
3. Documentation
4. Final TOKEN_LOG.md summary with total iterations

## Completion
Update BLUEPRINT.md checkboxes as you complete each item.
Output `<promise>BLASTER_COMPLETE</promise>` when all phases done and tests pass.
