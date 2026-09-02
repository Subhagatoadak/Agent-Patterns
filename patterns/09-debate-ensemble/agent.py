"""Debate / ensemble: N independent agents solve the same task in isolation,
and a judge picks the single best candidate answer verbatim.

Contrast with `01-agent-swarm` (workers solve *different* subtasks, then an
aggregator *synthesizes* a new answer from all of them) and
`07-reflection` (one agent iterating against feedback across turns): here
every debater sees the exact same prompt, none of them see each other's
answers, and the final answer is not a rewrite - it's whichever debater's
raw answer the judge picked (common/critique.judge_select). This isolates
the classic ensemble/self-consistency bet: does paying for N redundant
attempts and a judgment call beat paying for one attempt
(`00-single-agent-baseline`)?

Debaters run with independent, empty conversation histories (no shared
context, true parallel-in-spirit redundancy - sequential here for
reproducibility, same tradeoff `01-agent-swarm` documents for its workers).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from common.critique import judge_select
from common.harness import PatternResult
from common.messaging import MessageLog
from common.providers import Provider, UsageTracker
from common.tasks import BenchmarkTask
from common.tools import run_tool_loop

DEBATER_SYSTEM = (
    "You are one of several independent agents each asked to solve the same task on your own. "
    "You cannot see any other agent's answer. Use tools if they help and give your best, "
    "self-contained final answer."
)

NUM_DEBATERS = 3


def run_task(task: BenchmarkTask, provider: Provider, model: str) -> PatternResult:
    tracker = UsageTracker()
    log = MessageLog()
    total_tool_calls = 0

    seed_facts = task.metadata.get("seed_facts")

    def fresh_messages() -> list[dict]:
        messages: list[dict] = []
        if seed_facts:
            messages.append(
                {"role": "user", "content": "Please remember the following for later: " + " ".join(seed_facts)}
            )
            messages.append({"role": "assistant", "content": "Understood."})
        messages.append({"role": "user", "content": task.prompt})
        return messages

    candidates: list[str] = []
    for i in range(NUM_DEBATERS):
        answer, tool_calls = run_tool_loop(provider, model, fresh_messages(), DEBATER_SYSTEM, tracker)
        total_tool_calls += tool_calls
        candidates.append(answer)
        log.post(f"Debater-{i + 1}", answer, label="candidate")

    verdict = judge_select(provider, model, tracker, task_prompt=task.prompt, candidates=candidates)
    log.post("Judge", verdict.raw_text, label="verdict")

    return PatternResult(
        final_answer=candidates[verdict.winner_index],
        tracker=tracker,
        num_tool_calls=total_tool_calls,
        num_agents_used=NUM_DEBATERS + 1,  # debaters + judge
        num_agent_messages=log.count,
        extra={"num_debaters": NUM_DEBATERS, "winner_index": verdict.winner_index, "judge_reason": verdict.reason},
    )
