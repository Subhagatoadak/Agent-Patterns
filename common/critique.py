"""Shared critic/judge helpers.

Two prompting shapes recur across patterns that involve one agent
evaluating another agent's output: "is this one candidate good enough, and
if not, what should change" (a critic) and "which of these N candidates is
best" (a judge). `02-agent-mesh` and `06-orchestrator-worker` hand-roll the
first; `07-reflection` and `09-debate-ensemble` need exactly this shared
logic, so it lives here once instead of four times.

Both helpers make one real `provider.generate` call, record it on the
caller's `tracker`, and parse a constrained response format - no free-form
LLM-judge scoring here (see `common/evaluators.py` for that, which is a
result-quality *evaluation* concern, not a within-pattern coordination one).
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from common.messaging import extract_after_prefix
from common.providers import Provider, UsageTracker

DEFAULT_CRITIC_SYSTEM = (
    "You are a critic reviewing a candidate answer to a task. If it fully and correctly "
    "satisfies the task, reply with EXACTLY 'APPROVED'. Otherwise reply with "
    "'REVISE: <concrete, actionable feedback>'."
)

DEFAULT_JUDGE_SYSTEM = (
    "You are a judge choosing the best of several candidate answers to the same task. Reply "
    "with EXACTLY one line, formatted 'WINNER <n>: <one-sentence reason>', where <n> is the "
    "1-based index of the best candidate."
)


@dataclass
class Critique:
    approved: bool
    feedback: str
    raw_text: str


def critique(
    provider: Provider,
    model: str,
    tracker: UsageTracker,
    *,
    task_prompt: str,
    candidate_answer: str,
    system: str = DEFAULT_CRITIC_SYSTEM,
) -> Critique:
    prompt = f"Original task: {task_prompt}\n\nCandidate answer:\n{candidate_answer}"
    resp = provider.generate([{"role": "user", "content": prompt}], model, system=system)
    tracker.record(resp)
    text = resp.text.strip()
    approved = text.upper().startswith("APPROVED")
    feedback = "" if approved else extract_after_prefix(text, "REVISE:")
    return Critique(approved=approved, feedback=feedback, raw_text=text)


@dataclass
class JudgeVerdict:
    winner_index: int  # 0-based index into the `candidates` list passed in
    reason: str
    raw_text: str


def judge_select(
    provider: Provider,
    model: str,
    tracker: UsageTracker,
    *,
    task_prompt: str,
    candidates: list[str],
    system: str = DEFAULT_JUDGE_SYSTEM,
) -> JudgeVerdict:
    if not candidates:
        raise ValueError("judge_select requires at least one candidate")

    listing = "\n\n".join(f"Candidate {i + 1}:\n{c}" for i, c in enumerate(candidates))
    prompt = f"Original task: {task_prompt}\n\n{listing}"
    resp = provider.generate([{"role": "user", "content": prompt}], model, system=system)
    tracker.record(resp)
    text = resp.text.strip()

    match = re.search(r"WINNER\s+(\d+)", text.upper())
    index = int(match.group(1)) - 1 if match else 0
    index = max(0, min(index, len(candidates) - 1))  # clamp: never trust the model's index blindly
    reason = text.split(":", 1)[1].strip() if ":" in text else text

    return JudgeVerdict(winner_index=index, reason=reason, raw_text=text)
