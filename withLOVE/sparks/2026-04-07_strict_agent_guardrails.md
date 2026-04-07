# Strict Agent Guardrails
**Date:** 2026-04-07
**Session:** hippo (continued)
**Captured by:** Sonnet
**Architecture pointer:** brain/access_rules.md, agent memory isolation

## The Raw Idea
Agents should have their own memory and not be able to read each other's memory. Secretary can read agent memory but only when the user explicitly says so, and it has to log that access. CLAUDE.md, BUILD.md, withLOVE — none of these should be read by any agent by default. Only when the user explicitly says "read CLAUDE.md" to a specific agent in that specific session. Shared memory (board, comms, overview) is fine — everyone reads that. But private memory is private.

## What It Actually Means
This is about trust boundaries and token efficiency simultaneously. Private memory = agents don't carry each other's baggage. The context at activation stays small and scoped. Authorization logging in comms.md means nothing happens invisibly — every elevated access is auditable.

The deeper point: agents are not assistants with full project context. They are specialists with narrow context. They know what they need to know for their job. Secretary is the only one who holds the full picture — and even she gets it incrementally, not by default.

## Where It Points
- `brain/access_rules.md` — Level 0, 1, 2, 3 definitions
- `brain/agents/*/memory.md` — private agent state
- `brain/shared/comms.md` — access log
- Secretary's decision loop: when to request Level 2 access

## Build Priority
now — already built, but this principle should guide every future agent added
