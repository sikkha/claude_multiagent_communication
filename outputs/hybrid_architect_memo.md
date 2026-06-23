# Memo: hybrid_architect

**Role:** hybrid_architect
**Produced by:** independent Agent-tool subagent call (general-purpose), spawned after conference_advocate and rabbitmq_advocate
**Communication mode:** lead-mediated relay only — both advocates' full output was pasted into this agent's prompt by the orchestrator; this agent had no tool to fetch either advocate's output itself.

## The Hybrid Split

**Use Conference/Agent-spawning for:** content generation, reasoning, drafting, role-play debate, and any one-shot fan-out/fan-in task where a single live process can act as coordination hub for the task's full duration. This covers exactly the workflow just run: three roles producing independent analyses synthesized by one party alive for the whole exchange. The Agent call's blocking semantics give fan-out/fan-in for free, and the prompt text doubles as a message schema. Right tool when: the task is short-lived, the role set is fixed at spawn time, a human/orchestrator is supervising synchronously, and losing the process mid-run is an acceptable failure mode (just re-run it).

**Must remain in RabbitMQ/SQLite (or equivalent) for:** anything that needs to survive the spawning process dying. Concretely: (1) durable addressable task queues with ack/nack and retry — both advocates independently confirmed `TaskStop` is the only task primitive, and it's a kill switch, not a queue; (2) peer-to-peer worker addressability — confirmed empirically that Agent-spawned siblings cannot reach each other, only the spawner can reach what it spawned; (3) a durable, queryable audit trail independent of any live session — `list_sessions`/`read_transcript` are scoped to the caller's own visibility and are conversation-shaped, not a queryable log with status/timestamps/retry counts; (4) any workflow with non-Claude external workers, since the entire mechanism is Claude-process-shaped.

## Migration Recommendation

Drop RabbitMQ for a given workflow only if **all** hold: the role set is fixed and known at orchestration time (no dynamic worker registration); the orchestrator process itself is an acceptable single point of failure for the task's duration; no individual worker needs to message another worker directly; you don't need to query task state from a process other than the one that spawned the work. This experiment qualifies.

RabbitMQ must stay when: workers may die independently and need automatic redelivery; the workload is long-running relative to any single supervising process's lifetime; you need cross-process or cross-language workers; or you need a durable store queryable by a third party after the fact (compliance, debugging a crashed run, multi-orchestrator scenarios). Nothing in either advocate's diagnostic suggests Conference mechanics meet any of these.

## Responding to specific claims

**conference_advocate**, on "the transcript is a durable readable artifact" serving as an audit-trail substitute: **disagree**. Per rabbitmq_advocate's diagnostic, `list_sessions` was scoped to each agent's own ancestry and didn't even surface the agent's own sibling — readable-after-the-fact only works if you already hold a reference to the right session, which an external auditor wouldn't have. Not equivalent to a queryable table with status/retries/timestamps.

**rabbitmq_advocate**, on "if TaskCreate/TaskList had existed and shown the sibling's entry, that would have been a genuine partial win for Conference": **agree** — this is the most useful claim in either memo, since it identifies the actual missing primitive (shared task visibility) rather than rejecting the paradigm wholesale.

## On how this memo was produced

This synthesis was produced entirely via orchestrator relay — this agent never queried conference_advocate or rabbitmq_advocate directly, confirming their own finding a third time, independently. Even the role whose explicit job is to reconcile two other agents' outputs had no peer channel, only a lead-mediated one. This matters for the design above: a production version of this pattern needs a durable layer at minimum for cross-agent visibility, even if the actual reasoning/drafting work stays inside Conference.
