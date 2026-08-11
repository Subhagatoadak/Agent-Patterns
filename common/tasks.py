"""Shared benchmark task suite.

Every pattern's benchmark.py runs (a subset of) these same tasks so results
are comparable across patterns, not just across providers. Each task has a
deterministic `scorer` (no LLM-judge dependency, so scoring itself never
costs tokens or introduces judge variance) that maps a final answer string
to a 0.0-1.0 score.

Categories:
  reasoning     - single-shot reasoning/math, best solved by one agent
  tool_use      - requires calling a provided tool correctly
  research      - multi-step, benefits from decomposition (swarm/orchestrator)
  coordination  - explicitly requires multiple specialized roles (mesh/a2a)
  memory        - requires recalling information from an earlier turn/session
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class BenchmarkTask:
    id: str
    category: str
    prompt: str
    scorer: Callable[[str], float]
    metadata: dict = field(default_factory=dict)


def _contains_all(keywords: list[str]) -> Callable[[str], float]:
    def score(answer: str) -> float:
        a = answer.lower()
        hits = sum(1 for k in keywords if k.lower() in a)
        return hits / len(keywords)

    return score


def _numeric_match(expected: float, tolerance: float = 0.01) -> Callable[[str], float]:
    def score(answer: str) -> float:
        nums = re.findall(r"-?\d+\.?\d*", answer.replace(",", ""))
        for n in nums:
            try:
                if abs(float(n) - expected) <= tolerance * max(1.0, abs(expected)):
                    return 1.0
            except ValueError:
                continue
        return 0.0

    return score


def _exact_ci(expected: str) -> Callable[[str], float]:
    def score(answer: str) -> float:
        return 1.0 if expected.strip().lower() in answer.strip().lower() else 0.0

    return score


TASK_SUITE: list[BenchmarkTask] = [
    BenchmarkTask(
        id="reasoning-01-arithmetic-word-problem",
        category="reasoning",
        prompt=(
            "A warehouse has 3 shelves. Shelf A has 42 boxes, shelf B has twice as many "
            "boxes as shelf A, and shelf C has 15 fewer boxes than shelf B. How many boxes "
            "are there in total? Answer with just the final number."
        ),
        scorer=_numeric_match(42 + 84 + 69),  # = 195
    ),
    BenchmarkTask(
        id="tool_use-01-weather-lookup",
        category="tool_use",
        prompt=(
            "Use the get_weather tool to look up the current weather in Paris, then tell "
            "me the temperature in Celsius as your final answer."
        ),
        scorer=_numeric_match(18.0, tolerance=0.5),
        metadata={"requires_tool": "get_weather", "tool_fixture": {"city": "Paris", "temp_c": 18.0}},
    ),
    BenchmarkTask(
        id="tool_use-02-calculator-chain",
        category="tool_use",
        prompt=(
            "Use the calculator tool to compute (128 * 7) - 56, then divide the result by 4. "
            "Give only the final numeric answer."
        ),
        scorer=_numeric_match(((128 * 7) - 56) / 4),
        metadata={"requires_tool": "calculator"},
    ),
    BenchmarkTask(
        id="research-01-multi-fact-brief",
        category="research",
        prompt=(
            "Produce a short brief covering three independent sub-questions: "
            "(1) name one benefit of microservice architecture, "
            "(2) name one drawback of microservice architecture, "
            "(3) name one common pattern used to mitigate that drawback. "
            "Structure the answer as three labeled bullet points."
        ),
        scorer=_contains_all(["benefit", "drawback", "pattern"]),
    ),
    BenchmarkTask(
        id="coordination-01-plan-review",
        category="coordination",
        prompt=(
            "Draft a one-paragraph rollout plan for a database migration, then critique your "
            "own plan for a rollback strategy and a monitoring strategy, and produce a final "
            "revised paragraph that addresses both critiques."
        ),
        scorer=_contains_all(["rollback", "monitor"]),
    ),
    BenchmarkTask(
        id="memory-01-recall-preference",
        category="memory",
        prompt=(
            "Earlier you were told the user's preferred deployment region is 'eu-west-1' and "
            "their team name is 'Nebula'. Recall both facts now and state them explicitly."
        ),
        scorer=_contains_all(["eu-west-1", "nebula"]),
        metadata={
            "seed_facts": [
                "The user's preferred deployment region is eu-west-1.",
                "The user's team name is Nebula.",
            ]
        },
    ),
    BenchmarkTask(
        id="memory-02-recall-after-distraction",
        category="memory",
        prompt=(
            "Before answering, first summarize in one sentence what a load balancer does. "
            "Then, separately, recall the ticket ID mentioned earlier in this session and "
            "state it as your final line."
        ),
        scorer=_exact_ci("INFRA-4471"),
        metadata={"seed_facts": ["The current support ticket ID is INFRA-4471."]},
    ),
]


def get_task(task_id: str) -> BenchmarkTask:
    for t in TASK_SUITE:
        if t.id == task_id:
            return t
    raise KeyError(f"Unknown task id: {task_id}")


def tasks_by_category(category: str) -> list[BenchmarkTask]:
    return [t for t in TASK_SUITE if t.category == category]
