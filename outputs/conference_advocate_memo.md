# Memo: conference_advocate

**Role:** conference_advocate
**Produced by:** independent Agent-tool subagent call (general-purpose), spawned in parallel with rabbitmq_advocate
**Communication mode:** lead-mediated relay only (see `logs/conference_trace.md`)

## Diagnostic findings (run by the agent itself, verbatim in substance)

1. **Tool inventory:** No tool named `TaskCreate`/`TaskList`/`TaskUpdate`/`TaskGet` exists anywhere in this agent's loaded or deferred toolset. The only "Task"-prefixed tool is `TaskStop`, confirmed by fetching its real schema to be a background-process kill switch, not a task board.
2. **Shared task list:** Could not create or read a shared task entry. No coordination surface exists for the agent itself.
3. **Direct agent-to-agent messaging:** No `SendMessage`, mailbox, `post_message`, or `notify_agent` tool exists, direct or deferred. The Agent tool's own description references a `SendMessage` concept for "continuing" a spawned agent, but that tool is not exposed to this agent, and in any case would only apply to agents *it* spawned — not to an independently-spawned sibling like rabbitmq_advocate.
4. **Session visibility:** `mcp__session_info__list_sessions` exists and was called. It returned 20 of 59 sessions, all `is_child: false` (none spawned by this agent), with unrelated human-readable titles. No session was identifiable as "rabbitmq_advocate."
5. **Explicit self-assessment:** "No, I could not have directly contacted rabbitmq_advocate without going through the orchestrator." Justification: no addressing tool, no shared task board, and `list_sessions` exposes only unfilterable, unrelated session metadata.

## Memo: Conference/Agent-spawning CAN replace RabbitMQ for this workflow shape

**Yes — for the lightweight, fan-out/fan-in shape of this workflow, Agent-spawning replaces most of what RabbitMQ + SQLite provided, with one real gap.**

**RabbitMQ features replaced, and how:**

- **Task dispatch** — the `Agent` call itself is the dispatch: a structured prompt sent at call time, no queue needed because dispatch is synchronous-on-demand.
- **Independent worker processes** — each `Agent` invocation runs as an isolated context (optionally `isolation: "worktree"` filesystem-sandboxed), functionally equivalent to an independent regional worker.
- **Inspector synchronization** — the orchestrator's `Agent` call blocks until the result returns; fan-out/fan-in falls out naturally from issuing multiple calls and collecting results, no polling loop required.
- **Shared task_id / correlation_id** — the orchestrator can mint a correlation ID and pass it into each prompt (e.g. `conf-vs-rmq-2026-06-21`), threading the same way a message header would, just carried as text.
- **Message schema** — a well-structured prompt (context, constraints, expected return format) functions as the schema; looser than JSON, but legible to a human auditor.
- **Markdown output / partial audit trail** — each agent's final response is a durable, readable artifact the orchestrator can log.
- **Local fallback reproducibility** — no broker dependency means prompts can be replayed directly with no infrastructure to restart.

**What it does NOT replace — stated plainly:**

The diagnostic above found **no addressable-agent messaging primitive** and **no shared task board**. This agent could not message rabbitmq_advocate directly, could not post a discoverable task it could read, and could not identify its session among 58 unrelated ones. Every coordination path runs through the orchestrator as a hub. Real losses: **no peer-to-peer worker communication, no durable queryable audit store (a transcript is not SQLite), no broker-level observability** (queue depth, retry counts, dead-letter inspection).

**Bottom line:** for a small, fixed number of roles, orchestrator-mediated, short-lived, human-supervised — Agent-spawning is a lighter substitute that trades broker infrastructure for orchestrator-hub coordination. It is not a drop-in replacement for RabbitMQ wherever decentralized peer messaging or durable queryable state at scale is required.
