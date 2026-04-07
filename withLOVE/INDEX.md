# withLOVE

> Read this before doing anything.

This folder contains sparks — flashes of insight from conversations with the user that are too important to lose in raw chat history but too rough to be architecture docs yet.

**Who captures:** Sonnet (fast, cheap, real-time)
**Who reads:** Opus (planning, before making architectural decisions)
**Who executes:** Sonnet or Haiku (after Opus has planned from sparks)

---

## How to Use This Folder

**If you are Opus planning a session:**
1. Read `INDEX.md` (this file)
2. Read `architecture_pointers.md` — see which sparks map to which parts of the build
3. Read only the sparks relevant to what you're planning
4. Then plan. Don't read raw session history. The sparks ARE the signal.

**If you are Sonnet capturing a spark:**
1. Create a new file in `sparks/` named `YYYY-MM-DD_short_title.md`
2. Follow the spark template (see bottom of this file)
3. Add a one-line pointer to `architecture_pointers.md`
4. Done. Don't over-process.

**If you are Haiku executing:**
1. Read `architecture_pointers.md` to find which spark section is relevant
2. Read only that spark
3. Execute what Opus planned

---

## What a Spark Is

A spark is NOT:
- A feature request
- A bug report
- A task

A spark IS:
- A conceptual insight the user expressed, often compressed and non-linear
- An idea that points toward a deeper architectural truth
- Something the user said that, if lost, would cost weeks to reconstruct

The user's communication style is dense. One message can contain three architectural decisions. Sparks preserve that compression instead of flattening it into tasks.

---

## Spark Template

```markdown
# [Title]
**Date:** YYYY-MM-DD  
**Session:** [session name]  
**Captured by:** [model]  
**Architecture pointer:** [which section/module this touches]

## The Raw Idea
[User's words, close to verbatim, with minimal editing]

## What It Actually Means
[Translation for Opus — what is the deep insight here]

## Where It Points
[Specific file/module/phase/section in Kevin's architecture]

## Build Priority
[now | next-phase | future-vision]
```

---

## Sparks Index

| Date | Title | Architecture Pointer | Priority |
|---|---|---|---|
| 2026-04-04 | Judgment Topology | EGO State, Trace, Training Signal | future-vision |
| 2026-04-07 | Event-Driven Agent Mesh | brain/ layer, inbox/trigger model, Secretary | now |
| 2026-04-07 | Secretary as Main Chick | brain/agents/secretary/, orchestration model | now |
| 2026-04-07 | Kevin vs Notes App — The Differentiator | Persona, Event 5 (meta-cognitive), proof of concept north star | now |
| 2026-04-07 | Strict Agent Guardrails | brain/access_rules.md, Level 0-3, memory isolation | now |
| 2026-04-07 | End-of-Session Protocol | CLAUDE.md, BUILD.md, withLOVE update discipline | now |
