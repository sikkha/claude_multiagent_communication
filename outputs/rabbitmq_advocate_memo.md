# Memo: rabbitmq_advocate

**Role:** rabbitmq_advocate
**Produced by:** independent Agent-tool subagent call (general-purpose), spawned in parallel with conference_advocate
**Communication mode:** lead-mediated relay only (see `logs/conference_trace.md`)

## Diagnostic findings (run by the agent itself, verbatim in substance)

1. **Tool inventory:** Searched loaded and deferred tools for `TaskCreate`/`TaskList`/`TaskUpdate`/`TaskGet`. None exist. The only "Task"-named tool is `TaskStop` — a cancel/stop control, not a task-board CRUD primitive.
2. **Shared task list:** Could not create the requested task object; no `TaskList` to query. No shared task-list surface exists at all, for this agent or, as far as it could detect, for anyone.
3. **Direct agent-to-agent messaging:** No `SendMessage`, mailbox, `notify_agent`, or `post_message` tool exists in its loaded or deferred sets. Its only multi-agent primitive, the `Agent` tool, communicates exclusively with subagents *it* launches — it has no addressing mechanism for an independently-spawned sibling such as conference_advocate.
4. **Session visibility:** `list_sessions` and `read_transcript` exist and were called. `list_sessions` returned 20 of 59 sessions, all `is_child: false`. **Notably, this agent's own current session did not appear in the list either.** No session was titled or identifiable as "conference_advocate."
5. **Explicit self-assessment:** "No." Justification: no shared task board for either side to post discoverable state into; no direct-addressing tool; `list_sessions` only surfaces sessions in its own visibility scope, which excluded both its own session and the sibling's.

## Memo: RabbitMQ + SQLite remains necessary

This memo is not theoretical — the agent ran the experiment live, inside the system being evaluated as RabbitMQ's replacement, and the results confirm the concern directly.

**Finding 1 — No durable, addressable task queue exists.** `TaskCreate`/`TaskList`/`TaskUpdate`/`TaskGet` analogs do not exist. The only comparable primitive, `TaskStop`, is a cancellation control. RabbitMQ's core value — a durable, inspectable, ack/nack-capable queue any worker can dequeue from, retry against, and that survives process death — has no analog. If a run dies mid-task, there is no broker state for a recovery worker to pick up; the work vanishes unless an upstream orchestrator happens to retry.

**Finding 2 — No agent-to-agent addressability exists.** No `SendMessage`, mailbox, or `notify_agent` tool is reachable from inside an agent run. The `Agent` tool only lets a process talk to subagents *it itself spawned* — it cannot reach a sibling spawned independently by a shared orchestrator, even one running the identical experiment at the same moment. RabbitMQ's exchange/routing-key model — any worker can publish to any queue any other worker is bound to, regardless of who spawned whom — is precisely what's missing. Two siblings here ran in total mutual isolation with provably zero channel between them. Coordination existed only as an artifact of the orchestrator manually collecting both outputs after the fact — exactly the brittle "stitch it together later" pattern message brokers exist to eliminate.

**Finding 3 — No shared, durable audit trail.** SQLite in the prior system gave a single durable record keyed by `task_id`, queryable independent of whether any particular agent process was still alive. `list_sessions`/`read_transcript` only expose sessions within the caller's own visibility scope, explicitly excluded the sibling, and are conversational-transcript-shaped rather than a structured, queryable task/message log with status, retries, and timestamps.

**Finding 4 — No external/non-Claude worker support.** Everything here is Claude-process-shaped — `Agent` spawns more Claude agents. RabbitMQ workers can be written in any language and run on any infrastructure, including non-LLM systems or cron jobs. There is no equivalent bridge.

**Acknowledged honestly:** had `TaskCreate`/`TaskList` existed and actually shown the sibling's entry, that would have been a genuine, partial win for the Conference model — a real shared coordination surface, even without ack/nack semantics. It does not exist; this is not dismissed for rhetorical convenience, it was searched for and found absent. Two agents running "the same test" at "the same time" produced zero verified contact, zero durable shared state, and zero observability into each other's existence — the exact failure mode RabbitMQ + SQLite was built to prevent.
