"""Orchestrator-worker: one fixed planner role explicitly dispatches named
subtasks to workers and collects their results itself.

Contrast with `01-agent-swarm`: swarm workers are interchangeable, an entry
member can just answer directly if a task doesn't need splitting, and
results are posted to a shared blackboard that *any* peer can read.
Here, the Orchestrator role is fixed and never solves anything itself -
even a single-step task is delegated to exactly one named worker - and
results are reported directly back to the Orchestrator, not broadcast.
This is the classic "planner + workers" hierarchy: predictable structure,
but every task pays the delegation overhead even when it didn't need it.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from common.harness import PatternResult
from common.providers import Provider, UsageTracker
from common.tasks import BenchmarkTask
from common.tools import run_tool_loop

ORCHESTRATOR_SYSTEM = (
    "You are the Orchestrator in a hierarchical multi-agent system. You never solve tasks "
    "yourself. Break the task into one or more concrete subtasks and assign each to a worker "
    "by responding with ONLY one line per subtask, formatted exactly 'ASSIGN <n>: <subtask>' "
    "where <n> starts at 1. If the task cannot be meaningfully split, assign it whole to a "
    "single worker as 'ASSIGN 1: <task>'."
)
WORKER_SYSTEM_TEMPLATE = (
    "You are Worker {worker_id} in a hierarchical multi-agent system. Solve exactly the subtask "
    "assigned to you by the Orchestrator, concisely, using tools if they help."
)
AGGREGATOR_SYSTEM = (
    "You are the Orchestrator in a hierarchical multi-agent system. Your workers have reported "
    "their results below. Synthesize them into one final, concise answer to the original task."
)

MAX_WORKERS = 6


def _parse_assignments(text: str) -> list[tuple[str, str]]:
    assignments = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("ASSIGN "):
            continue
        rest = line[len("ASSIGN "):]
        if ":" not in rest:
            continue
        worker_id, subtask = rest.split(":", 1)
        assignments.append((worker_id.strip(), subtask.strip()))
    return assignments[:MAX_WORKERS]


def run_task(task: BenchmarkTask, provider: Provider, model: str) -> PatternResult:
    tracker = UsageTracker()
    num_agent_messages = 0
    total_tool_calls = 0

    plan_resp = provider.generate([{"role": "user", "content": f"Task: {task.prompt}"}], model, system=ORCHESTRATOR_SYSTEM)
    tracker.record(plan_resp)

    assignments = _parse_assignments(plan_resp.text)
    if not assignments:
        # Orchestrator failed to produce a parseable plan - fall back to a single worker
        # handling the whole task, so the run still produces a scoreable answer.
        assignments = [("1", task.prompt)]

    worker_reports: list[dict] = []
    for worker_id, subtask in assignments:
        num_agent_messages += 1  # Orchestrator -> Worker dispatch
        worker_system = WORKER_SYSTEM_TEMPLATE.format(worker_id=worker_id)
        worker_messages = [{"role": "user", "content": subtask}]
        worker_answer, tool_calls = run_tool_loop(provider, model, worker_messages, worker_system, tracker)
        total_tool_calls += tool_calls
        num_agent_messages += 1  # Worker -> Orchestrator report
        worker_reports.append({"worker_id": worker_id, "subtask": subtask, "result": worker_answer})

    # The Orchestrator always synthesizes the final answer itself, even for a single
    # worker - no shortcut - so every task follows the same Orchestrator -> Worker(s)
    # -> Orchestrator path this pattern is meant to benchmark.
    report_text = "\n".join(
        f"[Worker {r['worker_id']}] subtask: {r['subtask']}\nresult: {r['result']}" for r in worker_reports
    )
    agg_prompt = f"Original task: {task.prompt}\n\nWorker reports:\n{report_text}"
    agg_resp = provider.generate([{"role": "user", "content": agg_prompt}], model, system=AGGREGATOR_SYSTEM)
    tracker.record(agg_resp)
    final_answer = agg_resp.text

    return PatternResult(
        final_answer=final_answer,
        tracker=tracker,
        num_tool_calls=total_tool_calls,
        num_agents_used=1 + len(worker_reports),  # orchestrator + workers
        num_agent_messages=num_agent_messages,
        extra={"num_workers": len(worker_reports)},
    )
