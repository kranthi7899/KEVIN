# Kevin vs Notes App — The Differentiator
**Date:** 2026-04-07
**Session:** hippo (continued)
**Captured by:** Sonnet
**Architecture pointer:** Persona, Event detection, Trace, cognitive texture

## The Raw Idea
This happened during Phase 2 testing. Persona processed ADA__Tasks.md and detected Event 5: an implicit meta-cognitive question about learning path — "want cheat sheet for packages next or protected objects primer?" The note didn't flag this as important. It was just the closing line. But Persona caught it as a genuine cognitive moment: uncertainty about what to learn next, depth:surface, confidence:0.6.

A notes app stores what you wrote. Kevin noticed you didn't know what to learn next.

## What It Actually Means
This is the proof of the core thesis. The differentiator isn't search, isn't organization, isn't AI summaries. It's that Kevin detects cognitive texture that the user themselves didn't consciously mark as important. The closing meta-question in a note is not important to a notes app. To Kevin it's signal: this person's learning path was unresolved here. That unresolved-ness is exactly what Kevin should surface a week later when the user returns.

The moment of "yes, that is where I was" — Event 5 is what that will feel like.

## Where It Points
- `kevin/persona/agent.py` — Event detection
- `kevin/models/signal.py` — EventType, EngagementDepth
- Phase 6 Retrieval — reconstructing this moment
- Success criteria for the proof of concept

## Build Priority
now — this is the north star for every build decision
