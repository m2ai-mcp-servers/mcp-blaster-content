# CLAUDE.md - Blaster Project

## Project Overview

**Name**: Blaster
**Type**: Content Quality Agent
**Architecture**: Ralph Loop (stop hook pattern)
**Status**: Planning / Early Development

## Objectives

- Build a content quality evaluation system
- Leverage Ralph Wiggum loop for iterative improvement
- Tech stack: TBD (pending architecture discussion)

## Key Concepts

### Ralph Loop Architecture
The Ralph Wiggum pattern uses a stop hook to intercept Claude's exit attempts, re-injecting the original prompt to continue iteration until:
1. Max iterations reached
2. Completion promise found in output
3. User cancels with `/cancel-ralph`

### Content Quality Agent
- Evaluates content against quality metrics
- Iteratively improves until quality threshold met
- Feedback mechanism: TBD

## Open Questions

1. **Tech stack** - FastAPI? Pure Python? Node.js?
2. **Content types** - What content is being evaluated?
3. **Quality metrics** - How is "quality" defined?
4. **Feedback mechanism** - Human, automated, or hybrid?

## Development Notes

- Project created: 2026-01-07
- GitHub: https://github.com/MatthewSnow2/blaster
