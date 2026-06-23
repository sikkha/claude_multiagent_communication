# Conference Trace

This log records, as factually as possible, what kind of "Conference / Agent Team" activity actually occurred during this experiment, distinguishing native capability from simulation. Each segment is tagged with one of:

- `NATIVE_CONFERENCE` — a real, independently-executing agent capability that genuinely exists in this environment.
- `SIMULATED_CONFERENCE` — an exchange that *looks* like inter-agent dialogue but was manufactured by the orchestrator manually copying text from one agent's return message into another agent's prompt. **This label does not imply any simulated engine or mechanism ran — it means a human/orchestrator-driven copy-paste produced the appearance of dialogue.** No software bridge of any kind connected the two agents.
- `UNAVAILABLE` — a capability that was searched for and confirmed absent.

**Note on terminology (corrected after direct verification against Anthropic's own docs, https://code.claude.com/docs/en/agent-teams):** there is no Anthropic feature literally named "Claude Conference." The closest real, named things are "Multiagent Orchestration" (a lead agent delegating to subagents, announced at Anthropic's "Code with Claude 2026" developer conference) and "Agent Teams" (an experimental, opt-in Claude Code feature, gated by `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`).

An earlier draft of this note claimed Agent Teams "does not let teammates message each other," sourced from a secondary blog. That claim was wrong and has been retracted — see `logs/limitations.md` for the correction. Anthropic's own docs describe Agent Teams as having a real `SendMessage` tool, a `Mailbox` architecture component, and a shared, file-locked task list, with teammates messaging each other directly by name. What is still true: this feature is disabled by default, and this session was checked directly (via `ToolSearch` for `SendMessage`, `Mailbox`, `TeammateIdle`, `TaskCreated`/`TaskCompleted`, and `team_name`) and none of those artifacts are present here. This experiment's UNAVAILABLE findings below describe this session, not a limitation of the named feature itself.

All timestamps are wall-clock approximate (the environment does not expose per-tool-call timestamps to the orchestrator; ordering below is call order, which is exact).

## Sequence of events

1. **[NATIVE_CONFERENCE]** Orchestrator (top-level session) spawned `conference_advocate` and `rabbitmq_advocate` as two separate `Agent` tool calls, issued in the same message (parallel dispatch). Each ran as an independent agent context (`general-purpose` type) with its own tool set, with no shared memory of the other's prompt or output. This is genuine independent execution — not one Claude turn role-playing two voices in a single response.

2. **[UNAVAILABLE]** Both `conference_advocate` and `rabbitmq_advocate`, asked to diagnose their own tool access, independently confirmed:
   - No `TaskCreate`/`TaskList`/`TaskUpdate`/`TaskGet` tool exists in their toolset (loaded or deferred). Only `TaskStop` exists, confirmed by schema fetch to be a process-kill control, not a task board.
   - No `SendMessage`, mailbox, `post_message`, or `notify_agent` tool exists anywhere in their toolset.
   - `mcp__session_info__list_sessions` exists and was called by both; it returned a flat list of unrelated past sessions (20 of 59), none identifiable as the sibling agent. One agent's own current session did not even appear in its own list.
   - Both explicitly self-reported: "No, I could not have directly contacted [the other role] without going through the orchestrator."

3. **[UNAVAILABLE]** Orchestrator separately confirmed via `ToolSearch` (querying `select:SendMessage` directly) that no `SendMessage` tool exists in the orchestrator's own toolset either, despite the `Agent` tool's description referencing `SendMessage` as the way to "continue" a previously spawned agent. The capability described in that tool's documentation is not actually exposed as a callable tool in this environment, for any role.

4. **[SIMULATED_CONFERENCE]** Orchestrator manually copied the full diagnostic + memo text from `conference_advocate` and `rabbitmq_advocate`'s returned messages into the prompt for the third agent, `hybrid_architect`, spawned in a subsequent `Agent` call. `hybrid_architect` then produced substantive agreement/disagreement with specific claims from each advocate. This is a real, content-accurate synthesis — but it is simulated *as inter-agent dialogue*, because `hybrid_architect` had no tool of its own to fetch, verify, or re-query either advocate; it only ever saw orchestrator-pasted text. `hybrid_architect` itself flagged this explicitly in its memo, unprompted to do so beyond a direct instruction to note the relay mechanism.

5. **[NATIVE_CONFERENCE]** Orchestrator spawned a fourth independent agent, `inspector`, in a separate `Agent` call, supplying it with the full relayed evidence and the strict pass/fail rule from the experiment brief. `inspector` was not told what verdict to reach and was instructed to be evidence-bound rather than diplomatic. Its verdict (`HYBRID_REQUIRED`) was independently derived from the seven-point checklist, not dictated by the orchestrator.

6. **[NATIVE_CONFERENCE]** Orchestrator used `TaskCreate`/`TaskUpdate`/`TaskList` (available at the orchestrator's own top level, confirmed absent for spawned teammates) to track its own five-step plan for running this experiment. This is a genuine shared-task-list primitive — but it is scoped to the orchestrator only, not to the teammate agents, and so does not satisfy the experiment's bar for teammate-to-teammate shared coordination state.

## Sender / recipient / message summary

| Step | Sender | Recipient | Channel | Message summary |
|---|---|---|---|---|
| 1 | Orchestrator | conference_advocate | Agent-tool prompt (one-shot) | Role brief + diagnostic instructions + memo request |
| 1 | Orchestrator | rabbitmq_advocate | Agent-tool prompt (one-shot) | Role brief + diagnostic instructions + memo request |
| 2 | conference_advocate | Orchestrator | Agent-tool return message | Diagnostic findings + memo |
| 2 | rabbitmq_advocate | Orchestrator | Agent-tool return message | Diagnostic findings + memo |
| 4 | Orchestrator | hybrid_architect | Agent-tool prompt (one-shot, with both prior outputs pasted in) | Relayed both advocates' claims + hybrid design request |
| 4 | hybrid_architect | Orchestrator | Agent-tool return message | Hybrid memo + responses to specific relayed claims |
| 5 | Orchestrator | inspector | Agent-tool prompt (one-shot, with full relayed trace) | All evidence + strict rule + verdict request |
| 5 | inspector | Orchestrator | Agent-tool return message | Verdict: HYBRID_REQUIRED |

**No row in this table has a teammate as both sender and recipient.** Every message passes through the orchestrator. This is the single most important fact this trace records.

## Summary classification

- Independent agent dispatch and execution: **NATIVE_CONFERENCE** (real).
- Inspector observing a full trace after the fact: **NATIVE_CONFERENCE** (real — this document and its sources are that trace).
- Direct peer-to-peer agent messaging: **UNAVAILABLE**.
- Shared, teammate-writable task list: **UNAVAILABLE** (a task list exists, but only for the orchestrator).
- Apparent "discussion" or "rebuttal" between agents: **SIMULATED_CONFERENCE** (content is genuine, channel is not — it was orchestrator copy-paste).
