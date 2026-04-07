# Kevin — Project Overview (Agent Read)

> Slim orientation for agents. This is NOT CLAUDE.md.
> Do not read CLAUDE.md unless user explicitly says so.

---

## What Kevin Is

A personal cognitive mapping system. Captures *how* a person knows — cognitive texture — not *what* they know.
Sits underneath existing tools (Notion, Obsidian, Cursor, Claude). Does not replace them.

## Core Vocabulary

```
Signal → Event → Trace → Memory Unit → Thread → Fabric → Cloth → Domain
```

- **Signal** — raw input from any source
- **Event** — moment of real cognitive engagement extracted from a Signal
- **Trace** — metadata on how the user engaged (hedging, questions, corrections, confidence)
- **Memory Unit (MU)** — smallest permanently stored unit
- **Thread** — trajectory of MUs that belong together
- **EGO** — personal interpretive lens that produces MUs
- **Persona** — sensory filter layer, detects Event boundaries, does NOT interpret

## Current Phase

- Phase 0: Complete — all scaffolding, data models, dependencies
- Apple Notes: Connected — 79 notes in `data/notes/`
- Phase 1: Next — Reference Model + g-space (blocked on domain selection)

## Active Agents

| Agent | Role |
|---|---|
| Secretary | Orchestrator, user-facing, task router, board keeper |
| Labboy | Research and analysis, processes assigned tasks |
| Deskboy | File watcher, ingestion trigger, data/notes/ monitor |

## Key Constraints (agents must know)

- Do NOT store code in Memory Units — store what sessions reveal about understanding
- Persona filters only. EGO interprets. Never conflate.
- Cold start: declare uncertainty, do not fabricate warmth
- Agents do not contact the user directly — Secretary presents
- All cross-agent communication routes through Secretary

## Tech Stack (brief)

Python 3.11, Claude API (claude-sonnet-4-6), ChromaDB, NetworkX, LangGraph, SQLite
