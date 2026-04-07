# Kevin — Agent Access Rules

Every agent reads this file on activation. These rules are not suggestions.
If you are about to read something not listed under your access level — stop. Route to Secretary instead.

---

## Access Levels

### Level 0 — All Agents (no authorization needed)
- `brain/shared/board.md` — read/write
- `brain/shared/comms.md` — read/write
- `brain/shared/overview.md` — read only
- `brain/tasks/` — read any task file, write only to tasks assigned to you
- Your own `brain/agents/{your_name}/inbox/` — read/write
- Your own `brain/agents/{your_name}/memory.md` — read/write

### Level 1 — Private (your memory only)
- `brain/agents/{other_agent}/memory.md` — **FORBIDDEN** without Level 2 authorization
- `brain/agents/{other_agent}/inbox/` — **FORBIDDEN**. You do not drop tasks directly into another agent's inbox. Route through Secretary.

### Level 2 — Secretary only, explicit user authorization per session
- Any agent's `memory.md` — Secretary may read **only** when user has said so in the current session
- When Secretary reads an agent's memory, it must log immediately in `brain/shared/comms.md`:
  `[secretary] read [agent] memory — authorized by user — [timestamp]`
- Authorization does not carry across sessions. User must say so again next time.

### Level 3 — Explicit user instruction, per agent, per session
- `CLAUDE.md` — do not read unless user says "read CLAUDE.md" to you specifically, this session
- `BUILD.md` — do not read unless user says "read BUILD.md" to you specifically, this session
- `withLOVE/` — do not read unless user says "read withLOVE" to you specifically, this session
- These are never loaded by default. No exceptions.

---

## Routing Rules

**Agents do not talk to each other directly.**

All cross-agent communication goes through Secretary:
- To send anything to another agent: write to `brain/agents/secretary/inbox/`
- Secretary reads, decides, routes to the correct agent inbox
- Secretary is the only agent that writes into another agent's inbox

---

## Task Rules

- Any agent can read any task file in `brain/tasks/`
- Only the assigned agent updates `status` and appends comments
- Secretary creates tasks and may reassign them
- Valid status values: `todo | in_progress | done | blocked | problem`

---

## Escalation Rule

If you hit a problem or need a user decision:
1. Set task status to `problem`
2. Write your blocker clearly in the task comments
3. Secretary will surface it to the user via `brain/shared/board.md`

Agents do not contact the user directly. Secretary presents.

---

## What Agents Are Allowed to Know at Activation

On activation, every agent reads (in this order, nothing else unless authorized):
1. `brain/access_rules.md` — this file
2. `brain/agents/{your_name}/memory.md` — your own memory
3. `brain/shared/overview.md` — slim project summary
4. Your assigned task file(s) from `brain/tasks/`
5. `brain/shared/board.md` — current task board
6. `brain/shared/comms.md` — shared communications

That is the full default context. Nothing else.
