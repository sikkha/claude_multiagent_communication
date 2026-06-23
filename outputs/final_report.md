# Final Report: Can Claude Conference / Agent Teams Replace RabbitMQ?

## Executive summary

This was a coordination test, not a content-quality test. We spawned three independent teammate agents (`conference_advocate`, `rabbitmq_advocate`, `hybrid_architect`) plus an `inspector`, using the `Agent` tool available in this environment, and empirically checked whether they could communicate as peers — directly, via a shared task list, or via a mailbox — the way RabbitMQ-connected workers would.

They could not. All four agents independently confirmed the same thing: no agent-to-agent messaging tool exists, no shared task list is visible to spawned teammates (one exists, but only for the top-level orchestrator), and the only cross-agent "discussion" that occurred was manufactured by the orchestrator manually copying one agent's output into another's prompt. The final verdict is **HYBRID_REQUIRED**.

## Setup

- Working folder: `claude_conference_test/` (this folder only).
- Mechanism tested: the `Agent` tool (subagent spawning), the `Task*` tool family (shared task list), and `mcp__session_info__*` (cross-session visibility) — the closest analogs to "Conference / Agent Teams" actually present in this environment.
- No RabbitMQ, no external services, no extra packages were used, per the experiment brief.

## What was tested

Four roles, each a separate `Agent` call:

1. `conference_advocate` — argues Conference can replace RabbitMQ; runs a self-diagnostic of its own tool access.
2. `rabbitmq_advocate` — argues RabbitMQ+SQLite remains necessary; runs the same self-diagnostic.
3. `hybrid_architect` — given both advocates' output (relayed by the orchestrator), designs a hybrid split and responds to one specific claim from each.
4. `inspector` — given the full relayed trace, applies the experiment's strict seven-point rule and produces a verdict.

## What happened

`conference_advocate` and `rabbitmq_advocate` were spawned in parallel and ran genuinely independently — confirmed by the fact that neither could see the other's output, and each had to be told the other's role only by name. Both ran identical diagnostics and reached identical conclusions about their own connectivity: no `SendMessage`/mailbox tool, no `TaskCreate`/`TaskList` access (only `TaskStop`, a kill switch), and a `list_sessions` tool that returned unrelated sessions with no way to identify the sibling agent.

`hybrid_architect` was then spawned with both advocates' full text manually pasted into its prompt. It produced a real, substantive hybrid design and explicitly agreed/disagreed with specific claims from each advocate — but it also explicitly noted, unprompted beyond a direct instruction to check, that it never queried either advocate itself; the orchestrator was the only channel.

`inspector` was spawned last, given the full trace, and applied the seven-point strict rule independently. It found three outright failures (shared task list, direct/mailbox messaging, native file persistence) and one partial (post-hoc auditability), and concluded `HYBRID_REQUIRED`.

## Evidence of communication

See `logs/conference_trace.md` for the full sender/recipient/channel table. The short version: every single row has the orchestrator as either sender or recipient. No row has one teammate as both sender and recipient of a message to another teammate. The apparent "rebuttal" in `hybrid_architect`'s memo is real content but a simulated channel — confirmed and labeled as such in the trace log.

## Test matrix summary

Full results in `data/test_matrix.csv`. Of 10 dimensions: 2 PASS (independent execution, inspector synchronization), 4 FAIL (agent addressability, observability, failure handling, external worker compatibility), 3 PARTIAL (message durability, task correlation, reproducibility), 1 qualitative (best-use boundary — discussion-strong, orchestration-weak).

## Final verdict

**HYBRID_REQUIRED**

Per the strict rule in the experiment brief, REPLACE requires all seven criteria to pass. Three failed outright (shared task list, direct/mailbox messaging, native file persistence at run time) and one was only partially satisfied (post-hoc auditability). That forecloses REPLACE. PARTIAL_REPLACE also does not cleanly apply, because its bar includes "shared coordination state," which was never extended to the teammates — only the orchestrator had a task list. The result is not CANNOT_ASSESS either: native independent agent dispatch *is* available and *was* demonstrated working correctly for fan-out/fan-in and synthesis. What is missing is specifically the peer-messaging and durable-orchestration layer that RabbitMQ+SQLite provided.

## Recommendation

Use Agent-spawning for the discussion/drafting/synthesis layer of small, fixed-role, short-lived, human- or orchestrator-supervised workflows — it is genuinely good at this, as `hybrid_architect`'s output shows. Keep RabbitMQ+SQLite (or an equivalent durable broker/store) for anything that must survive the orchestrator process dying, anything requiring direct worker-to-worker addressability, anything needing ack/nack/retry, and anything involving non-Claude external workers. Do not describe *this environment's* `Agent` tool as having "Conference" or "Agent Teams" peer messaging — what was found here is independent subagent dispatch with a single coordinating hub.

## Correction (post-publication)

Anthropic's real, named "Agent Teams" feature (Claude Code, experimental, gated by `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`) does support genuine peer-to-peer agent messaging — a documented `SendMessage` tool, a `Mailbox` architecture component, and a shared, file-locked task list that teammates self-claim from (confirmed by fetching https://code.claude.com/docs/en/agent-teams directly). An earlier internal draft of this experiment's notes claimed otherwise, citing a secondary blog source; that claim was wrong and has been retracted in `logs/limitations.md`.

That correction does not change this report's verdict, because the verdict describes what was empirically reachable in *this specific Cowork session*: `ToolSearch` found no `SendMessage`, `Mailbox`, `TeammateIdle`, `TaskCreated`/`TaskCompleted`, or `team_name` artifacts here, and all three spawned teammates independently confirmed the same absence. HYBRID_REQUIRED stands as the answer for this session. If Agent Teams is confirmed active in a different environment (e.g., a Claude Code CLI session with the experimental flag set), documented capabilities suggest a rerun there would score closer to PARTIAL_REPLACE — most of the strict-rule failures here (no shared task list, no direct messaging, no native file persistence) would likely flip to passes, while durable retry/ack and external non-Claude worker support would likely remain gaps. This is a documentation-based projection, not something this experiment tested.
