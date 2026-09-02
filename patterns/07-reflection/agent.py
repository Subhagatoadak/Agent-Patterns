"""Reflection: a single actor iteratively revises its own answer against a
critic's feedback (the actor-critic / self-refine loop).

Contrast with `02-agent-mesh`'s Critic edge (one specialized peer among
three, and mesh routing to it is optional and Drafter-decided) and
`06-orchestrator-worker` (no self-review at all): here there are exactly
two fixed roles - Actor and Critic - and the *entire* pattern is the
actor-critic loop, not one edge in a larger structure. This isolates the
cost/benefit of "let the model grade and fix its own homework" on its own:
every extra LLM call is bought purely by self-critique, not by
decomposition or specialization.

Flow:
  1. Actor produces a first-draft answer (tool loop, like the baseline).
  2. Critic reviews the draft against the task (common/critique.critique).
     If approved, done.
  3. Otherwise the actor revises using the critic's feedback, appended to
     its own conversation (so it revises WITH memory of its first attempt,
     not from a blank slate).
  4. Repeat up to MAX_REVISE_ROUNDS times; the last draft produced is the
     final answer even if never explicitly approved - matches how a real
     deployment would time out this loop rather than looping forever.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from common.critique import critique
from common.harness import PatternResult
from common.messaging import MessageLog
from common.providers import Provider, UsageTracker
from common.tasks import BenchmarkTask
from common.tools import run_tool_loop

ACTOR_SYSTEM = (
    "You are an agent producing a draft answer to a task, using tools if they help. Your draft "
    "will be reviewed by a critic and you may be asked to revise it, so aim for a complete, "
    "self-contained answer."
)

MAX_REVISE_ROUNDS = 2


def run_task(task: BenchmarkTask, provider: Provider, model: str) -> PatternResult:
    tracker = UsageTracker()
    log = MessageLog()
    total_tool_calls = 0

    messages: list[dict] = []
    seed_facts = task.metadata.get("seed_facts")
    if seed_facts:
        messages.append(
            {"role": "user", "content": "Please remember the following for later: " + " ".join(seed_facts)}
        )
        messages.append({"role": "assistant", "content": "Understood."})
    messages.append({"role": "user", "content": task.prompt})

    draft, tool_calls = run_tool_loop(provider, model, messages, ACTOR_SYSTEM, tracker)
    total_tool_calls += tool_calls

    num_rounds = 0
    approved = False
    for _ in range(MAX_REVISE_ROUNDS):
        num_rounds += 1
        verdict = critique(provider, model, tracker, task_prompt=task.prompt, candidate_answer=draft)
        log.post("Actor", draft, label="draft")
        log.post("Critic", verdict.raw_text, label="verdict")

        if verdict.approved:
            approved = True
            break

        messages.append({"role": "assistant", "content": draft})
        messages.append(
            {
                "role": "user",
                "content": f"[Critic feedback]: {verdict.feedback}\nRevise your answer accordingly.",
            }
        )
        draft, tool_calls = run_tool_loop(provider, model, messages, ACTOR_SYSTEM, tracker)
        total_tool_calls += tool_calls

    return PatternResult(
        final_answer=draft,
        tracker=tracker,
        num_tool_calls=total_tool_calls,
        num_agents_used=2,  # Actor + Critic, fixed regardless of round count
        num_agent_messages=log.count,
        extra={"num_revise_rounds": num_rounds, "approved": approved},
    )
