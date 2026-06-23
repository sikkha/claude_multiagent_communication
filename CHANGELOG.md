# Changelog

## 2026-06-23 — Folded in parallelism evidence from `agentic_parallism/`

- Moved a separate, previously-standalone experiment folder (`agentic_parallism/`) into this repo, since it directly tests one claim this experiment relies on: that the `Agent` tool spawns genuinely independent execution contexts rather than one process serializing several "voices."
- The folded-in evidence (`agentic_parallism/subagent_spawn_results.md` and `subagent_evidence/`) shows 10 real `Agent` spawns producing distinct, non-templated output, with later agents reacting to earlier ones' files and one agent (`agent_10`) capturing filesystem mtimes showing non-sequential write ordering across a ~32-second span.
- Added a section to `README.md` and `EXPERIMENT_REPORT.md` summarizing this precisely: it supports independent execution and is suggestive of timing overlap, but per the original experiment's own stated limitation, it does not rigorously prove wall-clock concurrency. The synthetic asyncio file in the same folder (`anchor_parallelism_test.py`) is a reference baseline only, not evidence about real Claude agents, and is kept clearly labeled as such.
- This does not change the `HYBRID_REQUIRED` verdict; it only adds supporting detail to the one criterion ("independent execution") that was already scored as a pass.

## 2026-06-23 — Correction after external pushback

- Retracted a claim in `logs/limitations.md` and `logs/conference_trace.md` stating that Anthropic's "Agent Teams" feature does not let teammates message each other. That claim was sourced from a secondary blog post and was wrong.
- Verified directly against Anthropic's own documentation (`https://code.claude.com/docs/en/agent-teams`): Agent Teams has a real `SendMessage` tool, a `Mailbox` architecture component, and a shared, file-locked task list — teammates do message each other directly.
- Re-confirmed this session (Claude Cowork, not Claude Code CLI) shows no trace of these primitives being active: `ToolSearch` found no `SendMessage`, `Mailbox`, `TeammateIdle`, `TaskCreated`/`TaskCompleted`, or `team_name` artifacts. The `HYBRID_REQUIRED` verdict for this specific session stands, but the corrected facts are now reflected in `README.md`, `logs/limitations.md`, `logs/conference_trace.md`, and `outputs/final_report.md`.
- Added `EXPERIMENT_REPORT.md` as a consolidated narrative entry point, `.gitignore`, `LICENSE` (MIT), and this changelog ahead of publishing the repo.
- Opened a live follow-up test: running the same debate prompt inside an actual Claude Code CLI session with `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` set, to empirically check whether the documented mechanism changes the verdict. Tracked as an open item; results pending.

## 2026-06-21 — Initial experiment

- Ran the four-role experiment (`conference_advocate`, `rabbitmq_advocate`, `hybrid_architect`, `inspector`) inside Claude Cowork.
- Applied the strict seven-point `REPLACE` checklist; verdict reached: `HYBRID_REQUIRED`.
- Published `experiment_plan.md`, `outputs/*.md`, `logs/*.md`, `data/test_matrix.csv`, `README.md`.
