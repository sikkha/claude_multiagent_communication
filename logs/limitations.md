# Limitations

## Missing capabilities (confirmed absent, not assumed)

- **No agent-to-agent messaging tool.** Searched via `ToolSearch` for `SendMessage`, mailbox, `post_message`, `notify_agent` — none exist anywhere in this environment, for the orchestrator or for any spawned teammate. This is despite the `Agent` tool's own description referencing `SendMessage` as a way to "continue" a previously spawned agent; that description does not correspond to an actually callable tool here.
- **No teammate-writable shared task list.** `TaskCreate`/`TaskList`/`TaskUpdate`/`TaskGet` exist for the orchestrator's top-level session only. All three spawned teammate agents independently confirmed these tools do not exist in their own toolsets.
- **No durable, queryable, cross-session audit store.** `mcp__session_info__list_sessions` exists, but it is scoped to the calling session's own visibility (ancestors/children), is conversation-transcript-shaped rather than a structured table with status/retry/timestamp fields, and in one case did not even surface the calling agent's own session.
- **No retry/ack/dead-letter mechanism.** The only "Task"-named tool available to teammates, `TaskStop`, is a cancellation primitive. There is no way observed in this environment to detect a failed teammate run, requeue it, or resume partial work.
- **No external/non-Claude worker bridge.** Every dispatch mechanism tested (`Agent`) spawns another Claude agent context. No mechanism was found for a non-LLM process to participate as a peer.

## Correction (post-publication): Agent Teams does support real peer messaging

An earlier version of this file stated, based on a secondary source (a mindstudio.ai blog post), that even Anthropic's named "Agent Teams" feature does not let teammates message each other. **That was wrong.** Direct retrieval of Anthropic's own documentation (https://code.claude.com/docs/en/agent-teams, fetched directly) describes a real, working peer-to-peer architecture:

- A **Mailbox**: "Messaging system for communication between agents" — listed as one of four core architecture components alongside the team lead, teammates, and task list.
- A real **`SendMessage`** tool, explicitly documented as "always available to a teammate even when `tools` restricts other tools." Any teammate can message any other teammate by name; messages are delivered automatically to recipients without polling.
- A **shared task list** with three real states (pending/in-progress/completed), task dependencies, and self-claiming via file locking to prevent race conditions between teammates claiming the same task.
- **Local, persistent storage**: team config at `~/.claude/teams/{team-name}/config.json` and a task list directory at `~/.claude/tasks/{team-name}/` that survives session resumption and is governed by the same retention settings as session transcripts.
- The official docs' own example prompt: *"Spawn 5 agent teammates to investigate different hypotheses. Have them talk to each other to try to disprove each other's theories, like a scientific debate."* This is presented as a real, working use case, not an aspiration.

This is a genuine correction to the earlier draft of this document, not a softened restatement. The architecture described in official documentation would satisfy several of the experiment's strict-rule criteria (direct messaging, shared task coordination state, local file persistence/audit trail) that this experiment found absent.

## What remains true for this specific experiment run

Agent Teams is **experimental and disabled by default**, gated behind the environment variable `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`, and documented as a *Claude Code terminal* feature (it references an "agent panel," tmux/iTerm2 split panes, and CLI-specific controls). Whether and how it surfaces inside Claude Cowork specifically — the product this experiment ran in — is not addressed in the docs found.

This session was checked directly for the artifacts the documentation says should exist if Agent Teams were active, and all were absent:

- `ToolSearch` for `Mailbox`, `TeammateIdle`, `TaskCreated`, `TaskCompleted`, `team_name` returned no matches.
- The `Agent` tool available in this session has no `team_name` parameter (the docs describe this as a real, if now auto-ignored, field on the Agent-Teams-integrated tool).
- No `SendMessage` tool exists for the orchestrator or for any of the three spawned teammates, confirmed by each agent's own independent `ToolSearch` call.
- The orchestrator cannot set `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` itself — that flag belongs to the host process configuration, not the orchestrator's own bash sandbox, so it could not be tested by setting it mid-experiment.

**Conclusion:** Agent Teams, as documented, is real and does what the architecture promises. It was not detectably active in this Cowork session at the time of this experiment. The HYBRID_REQUIRED verdict in `outputs/inspector_verdict.md` describes what was actually reachable and tested here — it should not be read as a claim that Anthropic's broader product line lacks peer-to-peer agent messaging. A rerun from an environment where Agent Teams is confirmed active (e.g., a Claude Code CLI session with the flag set) would likely score closer to PARTIAL_REPLACE, since the documented design still has gaps relevant to this experiment's criteria: task status can lag without automatic retry/ack (an admitted limitation in the docs), there is no bridge for non-Claude external workers, and there is one team per session with no nested teams. This is a documentation-based projection, not an empirical finding — it has not been tested.

## Other unverified items

- It remains possible that some other invocation path, account tier, or future release exposes Agent Teams or an equivalent mechanism inside Cowork specifically. This was not found via `ToolSearch` in this session.
- Whether `list_sessions` would behave differently if the spawned teammate sessions were long-running, named, or registered differently was not tested — the experiment used the default behavior of one-shot `Agent` calls returning a single final message.

## Manual / simulated parts of this experiment

- **The cross-agent "discussion"** in `outputs/hybrid_architect_memo.md` is real, substantive content — but the mechanism that delivered the other two agents' claims to `hybrid_architect` was the orchestrator manually copying text into a prompt, not a tool-based channel. This is marked `SIMULATED_CONFERENCE` in `logs/conference_trace.md`.
- **File persistence** of all teammate outputs was performed by the orchestrator after collecting each agent's return message, not by the teammate agents writing files themselves during their own run. No teammate agent was given or used a `Write` tool to persist its own output in this experiment.
- **The "correlation_id" used in prompts** (`conf-vs-rmq-2026-06-21`) was carried as plain text inside each prompt, not as a structured, system-enforced field. Nothing prevented an agent from ignoring or mistyping it; it functioned only because the orchestrator wrote it consistently.

## What this means for the verdict

None of the above were withheld or omitted to flatter Conference or to flatter RabbitMQ. They were searched for empirically by three independent agents plus the orchestrator, and the absence was consistent across all four. The `HYBRID_REQUIRED` verdict in `outputs/inspector_verdict.md` is built directly on this list.
