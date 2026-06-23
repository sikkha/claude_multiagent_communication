# Subagent Spawn Results

> **Note on folder path:** This experiment was originally run and recorded in a separate, standalone local folder (`/Users/kan/code/agentic_parallism`) before being folded into this repo on 2026-06-23 (see `../CHANGELOG.md`). The path appears verbatim below and throughout `subagent_evidence/` because it reflects exactly what each subagent observed and wrote at the time — it is preserved unedited as primary-source evidence. Merging this folder into the repo for GitHub upload is a packaging change only; it did not re-run, modify, or otherwise affect any subagent's behavior or output.

## Research question

Can Claude Code, acting as an orchestrator, spawn multiple subagents that independently operate inside the same working folder and leave distinct evidence of their activity?

This experiment does not test runtime parallelism, CPU-level concurrency, or LLM reasoning parallelism. It tests only whether independent subagent executions can be created, each with freedom to inspect and modify the shared folder.

## Method

1. Orchestrator created `subagent_evidence/` inside `/Users/kan/code/agentic_parallism` (the folder did not previously exist; no prior evidence files needed removal).
2. Orchestrator issued 10 separate Agent tool calls in a single batch, one per agent_id (`agent_01` … `agent_10`), each with the same broad instruction: inspect the folder, then create `subagent_evidence/{agent_id}.md` recording observations, the action taken, the reasoning, and a reflection proving independent judgment. Each agent could optionally add one additional artifact.
3. Orchestrator did not script or template the content of any evidence file — each agent used its own tools (file listing, reading, writing) to decide what to inspect and write.
4. Orchestrator verified the resulting directory contents, read every evidence file, and compiled this report.

## Number of subagents requested

10 (agent_01 through agent_10)

## Number of subagent evidence files produced

10 of 10. All expected files exist:

- subagent_evidence/agent_01.md
- subagent_evidence/agent_02.md
- subagent_evidence/agent_03.md
- subagent_evidence/agent_04.md
- subagent_evidence/agent_05.md
- subagent_evidence/agent_06.md
- subagent_evidence/agent_07.md
- subagent_evidence/agent_08.md
- subagent_evidence/agent_09.md
- subagent_evidence/agent_10.md

Plus four optional artifacts created by agents that chose to go beyond the required file:

- subagent_evidence/agent_07_note.txt
- subagent_evidence/agent_08_meta_observation.md
- subagent_evidence/agent_09_meta_observation.json
- subagent_evidence/agent_10_mtime_observation.txt

No two agents wrote to the same filename. No pre-existing project files (`anchor_parallelism_test.py`, `anchor_parallelism_trace.json`) were modified or deleted by any agent.

## Summary of each subagent's observed activity

**agent_01** — Read both pre-existing project files, noted the anchor script explicitly disclaims itself as a synthetic stand-in for real subagents, and used that distinction to justify skipping the optional artifact. Wrote only the required file.

**agent_02** — Independently read the same two files, anchored its report in specific numeric details (3.0s delay constant, 9.99x speedup, 45 overlap pairs) to make its report non-generic, and declined the optional artifact for similar but independently-worded reasons.

**agent_03** — Noted that the pre-existing trace JSON contains a simulated entry literally labeled "agent_03" and explicitly distinguished that from itself as a real subagent. Declined to re-run the Python script, reasoning that doing so risked looking like an overwrite of existing evidence.

**agent_04** — Read the script and trace file, observed that its own task is the "real" version of what the synthetic script only simulates, and chose minimalism deliberately rather than reflexively using the optional-artifact allowance.

**agent_05** — Explicitly noted the limits of its own visibility ("I have no direct visibility into sibling agents' timestamps"), reasoned about race conditions in shared-filesystem first-mover claims, and declined the optional artifact.

**agent_06** — Read roughly the first 60/40 lines of the two existing files, characterized the folder as having a "thesis" about parallelism, and treated its own restraint on the optional artifact as a deliberate trade-off rather than a default.

**agent_07** — Read agent_01's file before writing its own, noticed agent_01 had declined the optional artifact, and deliberately diverged by creating one anyway (`agent_07_note.txt`), reasoning that uniform restraint across agents would itself look templated. Flagged a naming-collision risk (synthetic trace row vs. real agent identity) not raised by agent_01.

**agent_08** — Read agent_01–03's files, observed all three had converged on declining the optional artifact for similar reasons, and used that convergence itself as grounds to diverge — creating a comparative meta-observation artifact (`agent_08_meta_observation.md`) analyzing the prior agents' decision patterns.

**agent_09** — Read agent_01–04's files, identified the same convergence pattern agent_08 found, and produced a structured JSON artifact (`agent_09_meta_observation.json`) comparing prior agents' decisions as new information rather than restating folder contents.

**agent_10** — Read agent_01–07's files, then went a step further: ran `stat` on all existing evidence files and reported actual modification timestamps, showing 7 sibling files written within roughly a 32-second span in an order that does not strictly match numeric agent_id order (e.g., agent_03's file predates agent_02's). Captured this in `agent_10_mtime_observation.txt` as direct filesystem evidence of concurrent/independent writes rather than a single sequential script.

## Whether any subagent created an additional artifact

Yes. Agents 07, 08, 09, and 10 each created one optional artifact beyond the required evidence file. Agents 01–06 explicitly considered and declined to create one, stating their reasoning in their evidence files.

## Evidence that subagents were not merely simulated by one central script

- **Divergent behavior, not just divergent wording.** Agents 01–06 all declined the optional artifact; agents 07–10 all created one. A single centralized script applying one fixed rule would not produce this split — each agent reasoned from the current folder state (including, for 07–10, the prior agents' own output) at the moment it acted.
- **Agents reacted to each other's prior output.** Agent_07 changed its behavior specifically because it had read agent_01's file. Agent_08 and agent_09 explicitly reasoned about the convergence pattern across agents 01–04 and chose to break it. Agent_10 closed a verification gap that agent_05 and agent_02 had explicitly flagged as something they personally couldn't check. This chain of cross-referencing is inconsistent with one script stamping out 10 identical copies — it required each invocation to actually read the live, changing state of the directory at a distinct point in time.
- **Independent filesystem timestamps.** Agent_10's own `stat` capture shows agent evidence files written across a ~32-second span in an order that does not match numeric ID order (agent_03 before agent_02, for example). A single script writing files in a fixed loop would produce strictly ordered timestamps matching agent_id order; this did not happen.
- **Distinct file sizes and content.** All 10 required files differ in length (953–5471 bytes range across evidence and artifact files) and in specific phrasing, examples, and conclusions — no two files are duplicates or templates with only the agent_id swapped.
- **No file collisions.** Ten separate write operations into the same shared directory produced ten distinct filenames with no overwrites, consistent with ten independent execution contexts following the same constraint ("don't overwrite siblings") rather than a single coordinating process serializing the writes itself.

## Pass/fail conclusion

**PASS.**

The subagent spawning test passes: Claude Code successfully spawned ten independent subagents, each of which inspected the working folder and produced a distinct evidence file under subagent_evidence/. This proves subagent spawning and workspace-level autonomy, but not runtime parallelism.

All pass conditions were met: 10/10 evidence files produced, each distinct, each correctly self-identifying its agent_id, each showing evidence of folder inspection, each describing an independent action and judgment, and no agent overwrote another's work.

## Limitations

- This experiment does not establish true wall-clock parallel execution of the 10 subagents — the orchestrator issued all 10 Agent calls in one batch, but the underlying scheduling (sequential, interleaved, or concurrent) is not directly observable from the orchestrator's side. Agent_10's mtime evidence is suggestive of overlapping execution windows but is not a rigorous concurrency proof.
- The later agents (07–10) had access to earlier agents' output files and used that access to deliberately diverge in behavior. This is itself evidence of independent judgment, but it also means agents were not all acting from a fully identical, isolated starting state — later agents had strictly more information available than earlier ones.
- "Independent reasoning" is inferred from the content and divergence of each agent's natural-language report; this is suggestive, not a formal proof of underlying model independence.
- The pre-existing `anchor_parallelism_test.py` / `anchor_parallelism_trace.json` files in the folder are an unrelated prior synthetic experiment (asyncio-simulated agents) and were correctly left untouched by all 10 subagents; they are not part of this experiment's evidence but were referenced contextually by every agent.
