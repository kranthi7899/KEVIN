# Kevin — Build Status

> **Where are the chefs in the kitchen right now?**
> Paused at: End of Phase 2. Persona complete. Ready for Phase 3 (Pipeline + LangGraph).

---

## Current State (2026-04-07)

### Phase 0: Foundation ✓ COMPLETE
- ✓ All data models (Signal, Event, Trace, MemoryUnit, Thread, EGOState, ReferenceModel)
- ✓ TEM-augmented factorized representation (g + x + p vectors)
- ✓ Configuration system (`kevin/config.py`)
- ✓ Project structure (all directories, modules, __init__.py files)
- ✓ Dependencies installed
- ✓ Prompt templates (graph_seeder, persona_event_detection, persona_signal_typing, ego_mu_extraction, retrieval_reconstruction)
- ✓ LangGraph session state skeleton (`KevinSessionState`)

### Apple Notes Ingestion ✓ COMPLETE
- ✓ `kevin/ingestion/apple_notes.py` — AppleScript bridge, pulls notes → saves as .md
- ✓ Delta tracking via manifest (only pulls changed notes on repeat runs)
- ✓ 79 notes pulled across 10 folders (all except Quick Notes)
- ✓ Folders: ADA, business, Kevin, Linear algebra, Linear Regression, Machine learning, ML with MATH, Notes, psycology, WINTER

### Brain Layer ✓ COMPLETE
- ✓ `brain/access_rules.md` — strict Level 0-3 guardrails
- ✓ `brain/shared/board.md` — task board (Secretary maintains)
- ✓ `brain/shared/comms.md` — shared agent communications + access log
- ✓ `brain/shared/overview.md` — slim project summary for agents
- ✓ Secretary — memory, inbox, `secretary.py` (orchestrator, user-facing)
- ✓ Labboy — memory, inbox, `labboy.py` (research + analysis)
- ✓ Deskboy — memory, inbox, `deskboy.py` (file watcher + ingestion)
- ✓ `brain/tasks/_template.md` — task file format

**Run Secretary:**
```bash
python -m brain.agents.secretary.secretary "what's the status?"
```

### Phase 1: Reference Model + g-space ✓ COMPLETE
- ✓ `kevin/gspace/reference_graph.py` — ReferenceGraph (NetworkX DiGraph + typed relations)
- ✓ `kevin/gspace/graph_seeder.py` — Claude-powered triple extraction from notes
- ✓ `kevin/gspace/structural_embeddings.py` — node2vec → 64-dim g-vectors
- ✓ `kevin/gspace/path_integrator.py` — session trajectory tracking + return detection
- ✓ `scripts/seed_reference_graph.py` — seed a domain from Apple Notes folders

**Domain seeded:** `machine_learning` — 229 concepts, 411 typed relations, all g-vectors computed

**Run:**
```bash
python scripts/seed_reference_graph.py --domain machine_learning
```

### Phase 2: Persona ✓ COMPLETE
- ✓ `kevin/persona/agent.py` — PersonaAgent (signal typing + event detection)
- ✓ `kevin/persona/trace_extractor.py` — raw JSON trace → Trace dataclass
- ✓ `kevin/persona/prompts.py` — prompt loaders
- ✓ `prompts/persona_signal_typing.md` — signal type classification prompt
- ✓ `prompts/persona_event_detection.md` — event detection + trace extraction prompt
- ✓ `scripts/run_persona.py` — run Persona on any note file

**Verified on:**
- `ML_with_MATH__linear_algebra_for_NN.md` → 8 events, mostly synthesis (cheat-sheet format)
- `ADA__Tasks.md` → 5 events, questions + synthesis + application + meta-cognitive learning path uncertainty

**Run:**
```bash
python scripts/run_persona.py --file data/notes/ADA__Tasks.md
```

---

## Next: Phase 3 (Pipeline + LangGraph)

**What gets built:**
- `kevin/pipeline/state.py` — KevinSessionState TypedDict
- `kevin/pipeline/session.py` — LangGraph StateGraph (ingest → persona → locate → ego → store)
- g-space location logic (EGO locates Event in Reference Model → updates PathIntegrator)

**Blocked on:** Nothing. Ready to build.

---

## Status Summary

| Layer | Status |
|---|---|
| Scaffolding | ✓ Complete |
| Data Models | ✓ Complete |
| Apple Notes Ingestion | ✓ Complete |
| Brain Layer (agents) | ✓ Complete |
| Phase 1: Reference Model + g-space | ✓ Complete |
| Phase 2: Persona | ✓ Complete |
| Phase 3: Pipeline | → Next |
| Phase 4: EGO | → Pending |
| Phase 5: Storage | → Pending |
| Phase 6: Retrieval | → Pending |

---

## How to Resume

```bash
# Pull latest notes
python -m kevin.ingestion.apple_notes

# Talk to Secretary
python -m brain.agents.secretary.secretary

# Run Persona on a note
python scripts/run_persona.py --file data/notes/<note>.md

# Re-seed or extend the ML reference graph
python scripts/seed_reference_graph.py --domain machine_learning
```

---

## Known Issues / Watch List

- `Machine learning` Apple Notes folder is empty — add notes there if you want Kevin to pick them up
- `Notes` folder (39 notes) untouched — general notes, worth reviewing for domain assignment
- gensim version warning on node2vec run (cosmetic, no impact)
- Event type `UNKNOWN` appears when Persona detects engagement but type doesn't fit enum — `analysis` type should be added
- Signal typing always returns `lecture` for structured notes — needs more nuance

---

## Session Log

| Session | Date | Phase | What happened |
|---|---|---|---|
| orchestra | 2026-03-29 | Architecture | TEM identified, plan written |
| hippo | 2026-04-04 | 0 | All scaffolding, models, deps built |
| hippo (cont.) | 2026-04-07 | 1 + 2 | Apple Notes pipeline, brain layer, Phase 1 + 2 complete |
