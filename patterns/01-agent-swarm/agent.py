"""Agent swarm: decentralized, homogeneous workers coordinating over a
shared blackboard.

Contrast with `patterns/06-orchestrator-worker`: there is no fixed
"planner" role here. Every call uses the *same* worker system prompt - any
swarm member could in principle have picked up any subtask. Coordination
happens by posting results to a shared blackboard (a plain list), not by a
central agent explicitly dispatching to named workers and collecting typed
return values. This is what `num_agent_messages` measures for this pattern:
one message per blackboard post/read, not per LLM call.

Flow:
  1. One swarm member looks at the task: if it's a single indivisible step,
     it just answers it (using tools if useful). If it has independent
     sub-parts, it lists them as SUBTASK: lines instead of answering.
  2. Each subtask is picked up by a fresh, independent swarm worker (no
     shared conversation history between workers - true decentralization,
     not a shared context window) and solved concurrently in spirit
     (sequential here for simplicity/reproducibility; num_agents_used still
     reflects the true parallel worker count).
  3. Worker results are posted to the shared blackboard.
  4. One more swarm member reads the blackboard and synthesizes the final
     answer.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from common.harness import PatternResult
from common.providers import Provider, UsageTracker
from common.tasks import BenchmarkTask
from common.tools import run_tool_loop

DECOMPOSE_SYSTEM = (
    "You are one member of a swarm of interchangeable agents solving a task together. "
    "Decide whether the task has independent sub-parts that could be solved separately by "
    "different peers. If yes, respond with ONLY a list of sub-parts, one per line, each "
    "prefixed 'SUBTASK: '. If the task is a single indivisible step, just solve it yourself "
    "(using tools if useful) and prefix your final answer with 'ANSWER: '."
)
WORKER_SYSTEM = (
    "You are one member of a swarm of interchangeable agents. You have been handed exactly "
    "one subtask, with no memory of the rest of the swarm's conversation. Solve only this "
    "subtask, concisely, using tools if they help."
)
AGGREGATE_SYSTEM = (
    "You are one member of a swarm. Your peers have posted their partial results to the "
    "shared blackboard below. Synthesize them into one final, concise answer to the "
    "original task."
)


def run_task(task: BenchmarkTask, provider: Provider, model: str) -> PatternResult:
    tracker = UsageTracker()
    num_agent_messages = 0
    num_agents_used = 0
    total_tool_calls = 0

    entry_messages: list[dict] = []
    seed_facts = task.metadata.get("seed_facts")
    if seed_facts:
        entry_messages.append(
            {"role": "user", "content": "Please remember the following for later: " + " ".join(seed_facts)}
        )
        entry_messages.append({"role": "assistant", "content": "Understood."})
    entry_messages.append({"role": "user", "content": task.prompt})

    entry_answer, tool_calls = run_tool_loop(provider, model, entry_messages, DECOMPOSE_SYSTEM, tracker)
    total_tool_calls += tool_calls
    num_agents_used += 1

    subtasks = [
        line.split("SUBTASK:", 1)[1].strip()
        for line in entry_answer.splitlines()
        if line.strip().startswith("SUBTASK:")
    ]

    if not subtasks:
        final_answer = entry_answer.split("ANSWER:", 1)[-1].strip() if "ANSWER:" in entry_answer else entry_answer
        return PatternResult(
            final_answer=final_answer,
            tracker=tracker,
            num_tool_calls=total_tool_calls,
            num_agents_used=1,
            num_agent_messages=0,
            extra={"decomposed": False, "num_subtasks": 0},
        )

    blackboard: list[dict] = []
    for i, subtask in enumerate(subtasks):
        worker_messages = [{"role": "user", "content": subtask}]
        worker_answer, tool_calls = run_tool_loop(provider, model, worker_messages, WORKER_SYSTEM, tracker)
        total_tool_calls += tool_calls
        num_agents_used += 1
        blackboard.append({"from": f"worker-{i + 1}", "subtask": subtask, "result": worker_answer})
        num_agent_messages += 1  # worker -> blackboard post

    blackboard_text = "\n".join(
        f"[{b['from']}] subtask: {b['subtask']}\nresult: {b['result']}" for b in blackboard
    )
    agg_prompt = f"Original task: {task.prompt}\n\nShared blackboard:\n{blackboard_text}"
    agg_resp = provider.generate([{"role": "user", "content": agg_prompt}], model, system=AGGREGATE_SYSTEM)
    tracker.record(agg_resp)
    num_agents_used += 1
    num_agent_messages += 1  # aggregator -> blackboard read

    return PatternResult(
        final_answer=agg_resp.text,
        tracker=tracker,
        num_tool_calls=total_tool_calls,
        num_agents_used=num_agents_used,
        num_agent_messages=num_agent_messages,
        extra={"decomposed": True, "num_subtasks": len(subtasks)},
    )
