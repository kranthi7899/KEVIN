# Secretary as Main Chick
**Date:** 2026-04-07
**Session:** hippo (continued)
**Captured by:** Sonnet
**Architecture pointer:** brain/agents/secretary/, orchestration model

## The Raw Idea
"Main chick is the sec." You can talk to individual agents directly if you want, but Secretary is the hub — she's the one who knows everything, routes everything, presents everything. She's not just a router. She's the person in charge of the kitchen. The user communicates with her and she decides what happens. Other agents never surface to the user unless the user specifically goes to them.

## What It Actually Means
This is a single point of contact model. The user's cognitive load is zero — they don't manage agents, don't know which one is running, don't care. They say what they want. Secretary translates that into tasks, activates what's needed, presents results. Secretary has elevated access (Level 2) but only exercises it when the user authorizes. She's trusted but not unconditional.

The word "main chick" is precise — it implies primary relationship, not exclusive. You can go to the others when you want. But she's the default, the one who has the full picture.

## Where It Points
- `brain/agents/secretary/memory.md` — Secretary's full orchestration knowledge
- `brain/agents/secretary/secretary.py` — activation script
- `brain/shared/board.md` — Secretary's view of everything
- The decision loop in secretary/memory.md

## Build Priority
now
