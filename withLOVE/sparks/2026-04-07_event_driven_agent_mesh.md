# Event-Driven Agent Mesh
**Date:** 2026-04-07
**Session:** hippo (continued)
**Captured by:** Sonnet
**Architecture pointer:** brain/ layer, agent orchestration, Secretary

## The Raw Idea
Agents shouldn't run all the time — power and cost constraint. They should sleep and wake on triggers. Each agent has an inbox. Tasks get dropped there. When something lands in the inbox, the agent wakes, reads its own memory + the task + shared context, executes, writes result, sleeps again. Secretary is the hub. User only ever talks to Secretary. Secretary decides which agents to spin up. Agents don't talk to each other directly — everything routes through Secretary.

## What It Actually Means
This is an actor model with a file system as the message bus. Each agent is stateless at rest — its memory file IS its persistent state. Activation is cheap because context is small and scoped. The inbox is the queue. Secretary is the dispatcher. The user never manages infrastructure — they talk to one agent and the rest is invisible.

The key insight: token cost is real. Don't run agents for things Secretary can handle in one read. Only spin up when the job genuinely needs it.

## Where It Points
- `brain/agents/*/inbox/` — message queues
- `brain/agents/*/memory.md` — persistent agent state
- `brain/access_rules.md` — what each agent can see
- `brain/shared/board.md` — Secretary's view of everything
- Future: file watcher / cron trigger for automated wake

## Build Priority
now
