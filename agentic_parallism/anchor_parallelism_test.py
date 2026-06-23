"""
Anchor Parallelism Test
-----------------------

Purpose:
Prove that 10 independent "subagent-shaped" tasks can run concurrently
under an asyncio orchestration harness.

This is NOT yet testing real LLM subagents.
This is the deterministic anchor test.

Expected result:
- Sequential run: about 30 seconds
- Parallel run: about 3 seconds
- Parallel speedup: about 8x-10x
"""

import asyncio
import json
import time
from dataclasses import dataclass, asdict
from typing import List


NUM_AGENTS = 10
SLEEP_SECONDS = 3.0


@dataclass
class AgentResult:
    agent_id: str
    mode: str
    started_at: float
    ended_at: float
    duration_s: float
    answer: str


async def sleepy_subagent(agent_id: str, mode: str, delay: float = SLEEP_SECONDS) -> AgentResult:
    """
    A deterministic fake subagent.

    It behaves like a subagent call with controlled latency:
    - records start time
    - waits for delay seconds
    - records end time
    - returns a structured result
    """
    started_at = time.perf_counter()

    await asyncio.sleep(delay)

    ended_at = time.perf_counter()

    return AgentResult(
        agent_id=agent_id,
        mode=mode,
        started_at=started_at,
        ended_at=ended_at,
        duration_s=ended_at - started_at,
        answer=f"{agent_id} completed after controlled async delay.",
    )


async def run_sequential(agent_ids: List[str]) -> List[AgentResult]:
    """
    Baseline condition:
    Run each subagent one after another.
    """
    results = []

    for agent_id in agent_ids:
        result = await sleepy_subagent(agent_id, mode="sequential")
        results.append(result)

    return results


async def run_parallel(agent_ids: List[str]) -> List[AgentResult]:
    """
    Parallel condition:
    Launch all subagents first, then await them together.
    """
    tasks = [
        sleepy_subagent(agent_id, mode="parallel")
        for agent_id in agent_ids
    ]

    results = await asyncio.gather(*tasks)

    return list(results)


def calculate_overlap(a: AgentResult, b: AgentResult) -> float:
    """
    Return the overlap duration in seconds between two task intervals.
    """
    overlap_start = max(a.started_at, b.started_at)
    overlap_end = min(a.ended_at, b.ended_at)
    return max(0.0, overlap_end - overlap_start)


def summarize_results(results: List[AgentResult], total_wall_time: float) -> dict:
    """
    Produce basic timing and overlap statistics.
    """
    pairwise_overlaps = []

    for i in range(len(results)):
        for j in range(i + 1, len(results)):
            pairwise_overlaps.append(calculate_overlap(results[i], results[j]))

    overlapping_pairs = sum(1 for x in pairwise_overlaps if x > 0)

    return {
        "mode": results[0].mode if results else "unknown",
        "num_agents": len(results),
        "total_wall_time_s": total_wall_time,
        "average_agent_duration_s": sum(r.duration_s for r in results) / len(results),
        "max_agent_duration_s": max(r.duration_s for r in results),
        "min_agent_duration_s": min(r.duration_s for r in results),
        "overlapping_pairs": overlapping_pairs,
        "total_possible_pairs": len(pairwise_overlaps),
        "overlap_ratio": overlapping_pairs / len(pairwise_overlaps) if pairwise_overlaps else 0.0,
    }


def normalize_trace(results: List[AgentResult], run_started_at: float) -> list:
    """
    Convert raw perf_counter values into offsets from run start.
    This makes the trace easier to read.
    """
    trace = []

    for r in results:
        item = asdict(r)
        item["started_offset_s"] = r.started_at - run_started_at
        item["ended_offset_s"] = r.ended_at - run_started_at
        trace.append(item)

    return trace


async def main() -> None:
    agent_ids = [f"agent_{i:02d}" for i in range(1, NUM_AGENTS + 1)]

    print("=== Anchor Parallelism Test ===")
    print(f"Agents: {NUM_AGENTS}")
    print(f"Controlled delay per agent: {SLEEP_SECONDS:.1f}s")
    print()

    # Sequential baseline
    sequential_started_at = time.perf_counter()
    sequential_results = await run_sequential(agent_ids)
    sequential_ended_at = time.perf_counter()
    sequential_wall_time = sequential_ended_at - sequential_started_at

    sequential_summary = summarize_results(
        sequential_results,
        total_wall_time=sequential_wall_time,
    )

    # Parallel condition
    parallel_started_at = time.perf_counter()
    parallel_results = await run_parallel(agent_ids)
    parallel_ended_at = time.perf_counter()
    parallel_wall_time = parallel_ended_at - parallel_started_at

    parallel_summary = summarize_results(
        parallel_results,
        total_wall_time=parallel_wall_time,
    )

    speedup = sequential_wall_time / parallel_wall_time

    report = {
        "experiment": "anchor_parallelism_test",
        "num_agents": NUM_AGENTS,
        "controlled_delay_s": SLEEP_SECONDS,
        "sequential_summary": sequential_summary,
        "parallel_summary": parallel_summary,
        "speedup_factor": speedup,
        "sequential_trace": normalize_trace(sequential_results, sequential_started_at),
        "parallel_trace": normalize_trace(parallel_results, parallel_started_at),
    }

    with open("anchor_parallelism_trace.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("Sequential wall time:", f"{sequential_wall_time:.3f}s")
    print("Parallel wall time:  ", f"{parallel_wall_time:.3f}s")
    print("Speedup factor:      ", f"{speedup:.2f}x")
    print()

    print("Sequential overlap ratio:", f"{sequential_summary['overlap_ratio']:.2%}")
    print("Parallel overlap ratio:  ", f"{parallel_summary['overlap_ratio']:.2%}")
    print()

    if parallel_summary["overlap_ratio"] > 0.8 and speedup > 5:
        print("RESULT: PASS — parallel async execution confirmed.")
    else:
        print("RESULT: WEAK/FAIL — parallelism not clearly demonstrated.")

    print()
    print("Trace written to: anchor_parallelism_trace.json")


if __name__ == "__main__":
    asyncio.run(main())
