# Experiment Plan

## Purpose

Test whether Claude's "Conference / Agent Team" style collaboration (the `Agent` subagent-spawning tool available in this environment) can reproduce the coordination properties of a previous RabbitMQ + SQLite multi-agent system. This is a coordination test, not a content-quality test — the debate topic itself is deliberately simple.

## Roles

- **conference_advocate** — argues Conference/Agent Teams can replace RabbitMQ; must identify which RabbitMQ features it replaces; runs a self-diagnostic of its own tool access before writing its memo.
- **rabbitmq_advocate** — argues RabbitMQ+SQLite remains necessary; must identify which Conference features are insufficient; runs the same self-diagnostic.
- **hybrid_architect** — designs a hybrid split (what stays in Conference, what stays in RabbitMQ/SQLite) and responds to one specific claim from each advocate.
- **inspector** — reviews all three outputs plus the diagnostic evidence, applies the strict seven-point rule below, and produces a final verdict.

## Test matrix

Ten dimensions, each mapped to a RabbitMQ reference behavior and a concrete Conference test. Full results in `data/test_matrix.csv`:

1. Agent addressability — can one teammate directly message another?
2. Message durability — are messages stored in readable files/logs after the run?
3. Task correlation — can all teammate outputs be tied to one task identity?
4. Independent execution — are teammates genuinely independent sessions, or one answer role-playing multiple voices?
5. Inspector synchronization — can the inspector verify all teammates completed before synthesizing?
6. Observability — is there a trace showing who said what and when?
7. Reproducibility — can the workflow be rerun from a saved command/plan?
8. Failure handling — can failed teammate work be detected, recorded, and resumed?
9. External worker compatibility — can non-Claude workers participate natively?
10. Best-use boundary — is Conference best for discussion, orchestration, or both?

## Pass/fail criteria

**REPLACE** requires ALL of:
1. ≥3 teammate roles existed independently.
2. They shared a task list or equivalent coordination state.
3. They exchanged direct or mailbox-style messages.
4. At least one agent responded to another's specific claim, via a real channel (not orchestrator relay).
5. The inspector could observe the communication trace.
6. Outputs were persisted in files (by the agents, not just the orchestrator after the fact).
7. The run could be audited after completion, independent of the orchestrator's narrative.

**PARTIAL_REPLACE** if: discussion + shared coordination state + auditable local files exist, but durable queue semantics, external worker support, or retry/ack are missing.

**HYBRID_REQUIRED** if: strong for discussion, weak for durable orchestration/external workers/reproducible pipelines, and RabbitMQ/SQLite still has value.

**CANNOT_ASSESS** if: native Conference/Agent Teams is unavailable, only simulated single-answer roleplay occurred, or there is no observable trace of real peer-to-peer messaging.

## Avoiding the roleplay/real-collaboration confusion

The biggest risk in an experiment like this is mistaking one Claude turn writing three labeled paragraphs (roleplay) for genuine independent multi-agent execution. To avoid this:

- Every teammate role was spawned as a **separate `Agent` tool call**, not as a section of one response. This produces a genuinely separate execution context with its own tool access and no memory of sibling prompts.
- Each teammate was instructed to run a **self-diagnostic** of its own tool access and report findings verbatim, rather than asserting capabilities from training-data assumptions. This is the load-bearing design choice: it converts "does Conference support X" from a guess into an empirical, falsifiable check each agent ran on itself.
- Any place where the orchestrator manually relayed text between agents is explicitly logged as `SIMULATED_CONFERENCE` in `logs/conference_trace.md`, distinct from `NATIVE_CONFERENCE` (genuinely independent dispatch) and `UNAVAILABLE` (searched for, confirmed absent).
- The inspector was given the raw evidence and the strict rule, not a pre-written conclusion, and was explicitly instructed not to soften the verdict for diplomacy.
