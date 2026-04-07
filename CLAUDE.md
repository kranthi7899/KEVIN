# Kevin — CLAUDE.md

> A foundational memory layer for personal knowledge. Not a tool — a reflection of your mind.
> **Core thesis:** Notes capture the residue of understanding. Kevin captures the conditions that produced it.

---

## Before You Do Anything

Read `withLOVE/INDEX.md` first.

It contains sparks — compressed insights from the user that point directly into the architecture. These are not feature requests. They are the intent behind the build. If you skip them you will optimise for the wrong thing.

---

## What Kevin Is (and Is Not)

Kevin is **not** a notes app, second brain, search engine, or personalisation layer.
Kevin is a system that captures *how* a person knows — the cognitive texture of engagement — not *what* they know.

It sits **underneath** existing tools (Notion, Obsidian, Cursor, Claude). It does not replace them.

---

## Canonical Vocabulary

Always use these terms precisely. They are the architecture, not just labels.

```
Signal → Event → Trace → Memory Unit → Thread → Fabric → Cloth → Domain
```

| Term | Meaning |
|---|---|
| **Signal** | Raw unprocessed input from any source (Notion page, Claude conversation, Cursor session, YouTube, local file). An event in time, not a file. |
| **Event** | Discrete unit of cognitive engagement extracted from a Signal. The moment where real thinking happened. |
| **Trace** | Metadata on an Event: hedging language, questions asked, corrections made, time spent, confidence markers. Describes *how* the user engaged, not what they read. |
| **Memory Unit (MU)** | Smallest permanently stored unit. Fields: source, domain/subdomain, knowledge type, intent, depth signal, confidence scores, temporal metadata, relations to other MUs, narrative position. |
| **Thread** | Trajectory of MUs that belong together by texture/direction/origin. Forms automatically — never by user organisation. |
| **Fabric** | What forms when Threads in a domain weave together. The pattern of how this specific mind moves through a type of thinking. |
| **Cloth** | Fabric across a complete domain, accumulated over time. |
| **Domain** | Highest organisational level. Manifests around the user wherever they are. |

---

## Core Components

### EGO
The bound, personal interpretive lens. Tied to one user. Takes candidate Events from Persona + targeted internal memory retrieval → produces structured Memory Units.

- **Cold EGO** — little Signal accumulated; operates generically using Reference Model
- **Warm EGO** — enough Signal accumulated; processing becomes personally calibrated
- **EGO State** — structured evolving document: cognitive profile, domain depth map, learning patterns, narrative threads, evolution history. Updates asynchronously on threshold trigger, not with every Signal.
- Long-term: EGO State becomes training data for a fine-tuned personal model.

### Persona
Sensory layer between Signal and EGO. Filters noise, types Signal by modality, detects Event boundaries by **semantic shift** (not document structure), attaches minimal trace metadata. Does NOT interpret.

Signal types: `text | conversation | code | lecture | phenomena`

### User Model vs Reference Model
- **User Model** — Kevin's understanding of how *this user* holds knowledge (vague here, solid there, gaps present)
- **Reference Model** — Kevin's independent understanding of a domain from collective knowledge
- **The gap between them is where Kevin's value lives**

---

## System Architecture

```
Signal
  └─► Module 1: Ingestion
        └─► Persona (filter, type, detect Event boundaries)
              └─► EGO (extract, structure → Memory Unit)
                    └─► Module 2: Storage (vector + graph + version history)
                          └─► Module 4: Thread Formation (async)
                                └─► Module 5: Retrieval (reconstruction)
                                      └─► Module 6: Manifestation (Claude, Cursor, Notion)
```

### Module 1 — Ingestion

Two modes:
- **Passive** — reads existing sources (Notion, Obsidian, local files), delta tracking for updates
- **Active** — explicitly invoked (Claude Code session, team chat). Social sources (e.g. Slack) ALWAYS require explicit invocation. Never passive monitoring.

Source categories:
- Static: Notion, Obsidian, local files
- Session: Cursor, git, Claude Code
- Social: Slack (active-only)

**Claude Code integration:** reads CLAUDE.md, captures errors hit, corrections made, what was built and what remains unresolved. Does NOT store code — stores what the session reveals about understanding.

### Module 2 — Storage (hybrid)

| Store | Purpose | v1 | Scale |
|---|---|---|---|
| Vector store | Semantic similarity retrieval | ChromaDB (local) | Pinecone / Weaviate |
| Knowledge graph | MUs as nodes, typed edges | NetworkX (in-process) | Zep Graphiti / Neo4j |
| Version history | Delta log of every MU update | SQLite | PostgreSQL |
| Return event log | Every access logged (timestamp, duration, action type) | SQLite | PostgreSQL |

Graph edge types: `extends | contradicts | supports | questions | answers | precedes | follows`

### Module 4 — Thread Formation (async)

Three-step process:
1. Vector similarity — candidate MUs that are close
2. Graph relationship check — are they already connected?
3. LLM confirmation — connected trajectory, or just similar content?

### Module 5 — Retrieval

Not search — **reconstruction**. Three modes:
- **Session retrieval** — reconstruct state of understanding from a past session
- **Domain retrieval** — where do I stand? User Model vs Reference Model → precise gap analysis
- **Contextual retrieval** (passive) — Kevin auto-loads relevant MUs when user opens Cursor or Claude

### Module 6 — Manifestation

Kevin goes to the user. The user does not go to Kevin.

- **Claude** — Memory Units loaded as context before conversation begins
- **Cursor** — reads CLAUDE.md, surfaces gaps and connections
- **Notion/Obsidian** — writes back a lightweight annotation layer (depth signal, unresolved questions, connections to other MUs)

---

## Tech Stack (v1)

| Layer | v1 | Scale |
|---|---|---|
| Extraction / EGO / Retrieval | Claude API (claude-sonnet-4-6) | — |
| Persona agent | Claude Haiku / GPT-4o-mini | — |
| Vector store | ChromaDB (local) | Pinecone / Weaviate |
| Knowledge graph | NetworkX (in-process) | Zep Graphiti / Neo4j |
| Version history | SQLite | PostgreSQL |
| Pipeline orchestration | LangChain / LlamaIndex | — |
| Agent framework | LangGraph | — |
| Background tasks | Celery / asyncio | — |
| Primary interface | Claude Code / terminal | — |
| Secondary interface | Lightweight CLI | — |

---

## First Build — Proof of Concept

**Goal:** One session. One Memory Unit. One retrieval. Prove the loop works.

**Scenario:** Cursor session on backpropagation → Kevin captures cognitive texture → user returns one week later → Kevin reconstructs exactly where they were.

**Build sequence:**
1. Connect to Cursor session via CLAUDE.md + session log
2. Run Persona — type Signal, detect Event boundaries, attach Traces
3. Run EGO extraction — domain, knowledge type, depth signal, narrative position
4. Store one Memory Unit in ChromaDB with full schema
5. One week later: retrieve and reconstruct

**Success criteria:**
- User says "yes, that is where I was"
- Depth label matches user's honest self-assessment
- Zero extra steps from user during capture
- All schema fields populated correctly

---

## Key Constraints for Development

- **No passive monitoring of social sources.** Architectural constraint, not a preference.
- **Do not store code.** Store what the session reveals about the user's understanding.
- **Persona does not interpret.** It filters, types, and detects. EGO interprets.
- **Thread formation is automatic.** Never expose thread management to the user.
- **Prompts are first-class engineering artifacts.** Treat them with the same rigour as code. Build eval suites.
- **Scope discipline in v1.** One session, one MU, one retrieval — until the loop is proven.
- **Cold start honesty.** Kevin declares cold state rather than fabricating warmth.

---

## Open Questions (held for build phase)

- Social source invocation design (slash command / mention / dedicated agent)
- EGO evolution threshold — how many MUs trigger an evolution run
- MCP polling frequency
- EGO State review interface
- Thread threshold values
- Multimodal ingestion (images, diagrams, voice — architecture supports it, out of scope v1)
- Kevin's communication voice

---

## Future Vision

- **Fabric patterns** — signature of how a specific mind moves through ideas at scale
- **Collective memory** — team cognitive identity, not just shared storage
- **Cognitive proxy** — agent that thinks *as you would think*
- **EGO fine-tuning** — User Model becomes training data for personal model
- **Kevin as external cognitive identity** — portable across any system, tool, or collaborator

---

## Session History

| Session | Started | Phase | Status |
|---|---|---|---|
| **orchestra** | 2026-03-29 | Architecture | Complete — TEM identified, plan written |
| **hippo** | 2026-04-04 | 0 (Foundation) | Complete — all scaffolding, models, deps built |
| **hippo (cont.)** | 2026-04-07 | 1 + 2 | Complete — Apple Notes pipeline, brain layer, Phase 1 + 2 built |

---

## What Changed: hippo Session (2026-04-04)

### Major Addition: TEM-Augmented Architecture
**Before:** Kevin's architecture was conceptually sound but computationally unspecified. How should Events map to structural position? How should Threads form? What drives EGO State evolution?

**Now:** Integrated **Tolman-Eichenbaum Machine** (Whittington et al., Cell 2020) as the computational specification.

**Changes:**
1. **Factorized Representation** — Every MU now carries:
   - `g_vector` (64-dim) — structural position in domain graph (from node2vec)
   - `x_vector` (1536-dim) — sensory/content embedding (from Claude)
   - `p_vector` (1600-dim) — conjunctive binding: `concat(g_norm, x_norm)`
   
2. **Path Integration** — Session state tracks `g_current` + `g_history` (trajectory through g-space)
   - Smooth updates: `g_new = α * g_current + (1-α) * g_node`
   - Return detection: when trajectory revisits similar g positions

3. **Prediction Error as Event Signal** — Events detected not just by semantic shift, but by:
   - User Model vs Reference Model divergence
   - High divergence = richer MU, more processing
   - Low divergence = lightweight MU, routine traversal

4. **Slow/Fast Memory Split**:
   - `W_action` (slow, generalizing) = EGO State — domain-agnostic cognitive fingerprint
   - `M` (fast, specific) = ChromaDB session collections — domain + session scoped

5. **Cross-Domain Transfer via g-space**:
   - Same structural patterns appear in different domains
   - DTW on g_trajectories detects recurring abstract shapes
   - These become Threads (cross-domain cognitive signatures)

### Implementation: Phase 0 Complete
**Before:** CLAUDE.md + PRD, no code.

**Now:** Full scaffolding built:
- ✓ 6 data model classes with all TEM fields
- ✓ `kevin/config.py` — centralized configuration
- ✓ Module structure for Phases 1–9
- ✓ 5 prompt templates (first-class artifacts)
- ✓ Dependencies installed (anthropic, chromadb, networkx, node2vec, langgraph)
- ✓ LangGraph session state ready

### Comprehensive Plan: 9 Phases
**Before:** Vague "first build scenario" (one session, one MU, one retrieval).

**Now:** Detailed 9-phase implementation plan:
- Phase 0: Foundation ✓
- Phases 1–6: Core loop (Reference Model → Persona → EGO → Storage → Retrieval)
- Phases 7–8: Async infrastructure (Threads, EGO State evolution)
- Phase 9: CLI polish

Plan file: `/Users/kranthikoneti/.claude/plans/jazzy-doodling-willow.md`

### Session Naming
**Before:** Generic "orchestra" session tracking.

**Now:** Named session "hippo" — reflects the hippocampus metaphor.
- Session memory: `session_hippo.md`
- Build state: `BUILD.md` (updated per-session like chefs checking their mise en place)
- Architecture decisions: `CLAUDE.md` (updated to track evolution)

---

## What Changed: hippo (cont.) Session (2026-04-07)

### Apple Notes Ingestion
Connected Apple Notes as Kevin's first live data source via AppleScript bridge.
- 79 notes pulled from 10 folders into `data/notes/`
- Delta tracking via manifest — repeat runs only pull changed notes
- `kevin/ingestion/apple_notes.py`

### Brain Layer — Agent Coordination System
Built a multi-agent coordination system with strict access controls.
- `brain/access_rules.md` — Level 0-3 guardrails every agent reads on activation
- Secretary (orchestrator), Labboy (research), Deskboy (file watcher)
- Each agent has: private `memory.md`, `inbox/`, activation script
- Shared: `board.md`, `comms.md`, `overview.md`
- User only talks to Secretary. Secretary decides what to activate.
- Agents sleep at rest, wake on trigger. Token-conscious by design.

### Phase 1: Reference Model + g-space
Built the structural backbone of Kevin's knowledge representation.
- `kevin/gspace/reference_graph.py` — NetworkX DiGraph with typed relations
- `kevin/gspace/graph_seeder.py` — Claude extracts concept triples from raw notes
- `kevin/gspace/structural_embeddings.py` — node2vec → 64-dim g-vectors
- `kevin/gspace/path_integrator.py` — session trajectory tracking
- Domain `machine_learning` seeded: 229 concepts, 411 relations, all embedded

### Phase 2: Persona
Built the sensory layer — Signal typing + Event detection + Trace extraction.
- `kevin/persona/agent.py` — PersonaAgent (Haiku, fast, does not interpret)
- `kevin/persona/trace_extractor.py` — Trace dataclass from raw JSON
- `prompts/persona_signal_typing.md` + `prompts/persona_event_detection.md`
- Verified: detects synthesis, questions, application, and meta-cognitive moments
- Key result: ADA__Tasks.md Event 5 — Kevin caught learning path uncertainty that a notes app would never surface. This is the proof of the core thesis.

### Architecture Insight: Kevin vs Notes App
The differentiator is not search, not organization, not AI summaries.
It is that Kevin detects cognitive texture the user didn't consciously mark as important.
Event 5 (ADA__Tasks.md): closing meta-question about learning path — implicit, low confidence, surface depth. A notes app ignores this. Kevin stores it. This is what "yes, that is where I was" will feel like.

---

## Architecture Now

Same modules, but enhanced with TEM:

```
Signal
  └─► Persona (filter, type, detect via prediction error, extract Trace)
        │
        ├─► Reference Model ──► g-space (path integration)
        │     [NetworkX + node2vec]
        │
        └─► EGO (bind g + x → p, produce MU)
              │
              ├─► ChromaDB (fast session, slow persistent)
              ├─► NetworkX MU graph (typed relations)
              ├─► SQLite (version history, return log)
              │
              └─► Thread Formation (DTW g_trajectories)
                    └─► EGO State Evolution (W_action accumulation)
```

---

## End-of-Session Protocol

Before any session ends, the following must happen:
1. Update `BUILD.md` — what was built, what's next, known issues
2. Update `CLAUDE.md` Session History — new row for the session
3. Capture any architectural insights as sparks in `withLOVE/sparks/`
4. Update `withLOVE/INDEX.md` with new spark pointers
5. Update agent memories in `brain/agents/*/memory.md` if their responsibilities changed

This is mandatory. Not optional. A session that ends without these updates loses its trail.

---

## Brain Layer — Agent Coordination

Kevin has a multi-agent coordination system in `brain/`. Read `brain/access_rules.md` before doing anything that involves agents.

**The model:**
- User talks to Secretary. Secretary orchestrates everything.
- Agents sleep at rest, wake on trigger (inbox task or explicit invocation)
- All cross-agent communication routes through Secretary
- Strict access controls — agents cannot read each other's memory by default

**Agents:**
- **Secretary** — orchestrator, user-facing, task router. Run: `python -m brain.agents.secretary.secretary`
- **Labboy** — research and analysis. Run: `python -m brain.agents.labboy.labboy`
- **Deskboy** — file watcher, ingestion trigger. Run: `python -m brain.agents.deskboy.deskboy`

**Access levels (enforced by brain/access_rules.md):**
- Level 0: shared/ folder — all agents read/write
- Level 1: own memory.md — own agent only
- Level 2: other agent memory — Secretary only, explicit user authorization per session
- Level 3: CLAUDE.md, BUILD.md, withLOVE/ — no agent by default, user must say so explicitly

---

## Active Session

Session: **hippo (cont.)** (2026-04-07)
Status: Phase 1 + 2 complete. Ready for Phase 3 (Pipeline + LangGraph).
