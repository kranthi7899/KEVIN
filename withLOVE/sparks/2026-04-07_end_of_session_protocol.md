# End-of-Session Protocol
**Date:** 2026-04-07
**Session:** hippo (continued)
**Captured by:** Sonnet
**Architecture pointer:** CLAUDE.md, BUILD.md, withLOVE, Secretary

## The Raw Idea
New chat sessions read CLAUDE.md and BUILD.md and catch up — but they don't update them. So state gets lost between sessions. We need a protocol: before a session ends, BUILD.md gets updated with what was built, CLAUDE.md session history gets a new entry, and any architectural insights get captured as sparks in withLOVE. This should be automatic — not something the user has to remember.

## What It Actually Means
Right now this is a manual protocol baked into CLAUDE.md instructions. Long-term, Secretary handles it: at session end she sweeps, diffs what changed, writes the updates, captures sparks. The user says "we're done for today" and Secretary does the rest.

The spark/workflow distinction matters: BUILD.md captures what was built. withLOVE sparks capture the *why* and the *insight* behind it. Both matter. BUILD.md without sparks loses the intent. Sparks without BUILD.md lose the trail.

## Where It Points
- `CLAUDE.md` — Session History section, End-of-Session Protocol
- `BUILD.md` — phase completion tracking
- `withLOVE/sparks/` — insight preservation
- Future: Secretary end-of-session sweep

## Build Priority
now — already doing it manually, Secretary automation is next-phase
