# Architecture Pointers

> Maps each spark to the exact place in Kevin's codebase/architecture it affects.
> Opus reads this to know which sparks are relevant before planning.

---

| Spark | File | What to Change | Priority |
|---|---|---|---|
| [Judgment Topology](sparks/2026-04-04_judgment_topology.md) | `kevin/ego/agent.py` | Add `judgment_texture` field to MU extraction | next-phase |
| [Judgment Topology](sparks/2026-04-04_judgment_topology.md) | `prompts/ego_mu_extraction.md` | Add `judgment_texture` to output schema | next-phase |
| [Judgment Topology](sparks/2026-04-04_judgment_topology.md) | `kevin/models/ego_state.py` | Add `judgment_style` to `approach_tendencies` | next-phase |
| [Judgment Topology](sparks/2026-04-04_judgment_topology.md) | `kevin/models/memory_unit.py` | Add `judgment_texture` field to MemoryUnit | next-phase |
| [Judgment Topology](sparks/2026-04-04_judgment_topology.md) | EGO fine-tuning (future) | Training corpus must include reflexive + humor layers | future-vision |
| [Judgment Topology](sparks/2026-04-04_judgment_topology.md) | `kevin/models/reference_model.py` | Cultural context layer for culturally-embedded domains | future-vision |
