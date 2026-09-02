"""Evaluation-pattern library: reusable ways to judge the *quality* of a
pattern's final answer, orthogonal to which architecture pattern produced it.

This is a distinct concern from `common/tasks.py`'s deterministic scorers.
Those scorers are what `RunMetrics.score`/`success` are computed from for
every benchmark run (cheap, judge-free, exactly reproducible) - that never
changes. What lives here are the *other* evaluation strategies a real eval
framework needs alongside exact-match scoring, each with a real cost and
bias tradeoff (see docs/EVALUATION.md):

  deterministic_eval  - wraps a BenchmarkTask's own scorer (the baseline
                         every other evaluator here is compared against)
  llm_judge_eval       - a second model grades one answer 0-10 against the
                         task, with a rationale (classic "LLM-as-judge")
  rubric_eval          - grades one answer against an explicit checklist of
                         criteria instead of one holistic score (more
                         reproducible than a bare LLM-judge score, at the
                         cost of needing criteria written up front)
  pairwise_eval         - has a judge pick the better of two answers to the
                         same task, for comparing two patterns/providers
                         head-to-head instead of scoring each in isolation

Every LLM-based evaluator here makes one real `provider.generate` call and
records it on the caller's `tracker`, same discipline as the rest of this
repo: no simulated evaluation output, ever (see common/harness.py
DryRunProvider for the one intentional, clearly-labeled exception).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from common.providers import Provider, UsageTracker
from common.tasks import BenchmarkTask

# --------------------------------------------------------------------------
# Deterministic (wraps common/tasks.py scorers - zero extra cost)
# --------------------------------------------------------------------------


@dataclass
class EvalResult:
    method: str
    score: float  # 0.0-1.0
    rationale: str


def deterministic_eval(task: BenchmarkTask, answer: str) -> EvalResult:
    score = float(task.scorer(answer))
    return EvalResult(method="deterministic", score=score, rationale=f"scorer({task.id}) = {score:.2f}")


# --------------------------------------------------------------------------
# LLM-as-judge (holistic 0-10 score + rationale)
# --------------------------------------------------------------------------

LLM_JUDGE_SYSTEM = (
    "You are an impartial evaluator grading a candidate answer to a task. Score it from 0 "
    "(completely wrong or unusable) to 10 (fully correct and complete). Respond with EXACTLY "
    "two lines: 'SCORE: <0-10>' then 'RATIONALE: <one sentence>'."
)

_SCORE_RE = re.compile(r"SCORE:\s*(\d+(?:\.\d+)?)", re.IGNORECASE)
_RATIONALE_RE = re.compile(r"RATIONALE:\s*(.+)", re.IGNORECASE | re.DOTALL)


def llm_judge_eval(
    provider: Provider,
    model: str,
    tracker: UsageTracker,
    *,
    task_prompt: str,
    answer: str,
    system: str = LLM_JUDGE_SYSTEM,
) -> EvalResult:
    prompt = f"Task: {task_prompt}\n\nCandidate answer:\n{answer}"
    resp = provider.generate([{"role": "user", "content": prompt}], model, system=system)
    tracker.record(resp)
    text = resp.text.strip()

    score_match = _SCORE_RE.search(text)
    raw_score = float(score_match.group(1)) if score_match else 0.0
    score = max(0.0, min(raw_score, 10.0)) / 10.0  # clamp: never trust the judge's number blindly

    rationale_match = _RATIONALE_RE.search(text)
    rationale = rationale_match.group(1).strip() if rationale_match else text

    return EvalResult(method="llm_judge", score=score, rationale=rationale)


# --------------------------------------------------------------------------
# Rubric-based (explicit checklist, more reproducible than a bare LLM-judge
# score because each criterion is graded independently)
# --------------------------------------------------------------------------

RUBRIC_SYSTEM_TEMPLATE = (
    "You are an impartial evaluator grading a candidate answer against a fixed checklist of "
    "criteria. For EACH criterion below, respond with one line formatted exactly "
    "'<n>. PASS' or '<n>. FAIL', where <n> is the criterion's 1-based number. Do not add any "
    "other text.\n\nCriteria:\n{criteria_list}"
)


@dataclass
class RubricResult(EvalResult):
    criteria_results: dict[str, bool] = field(default_factory=dict)


def rubric_eval(
    provider: Provider,
    model: str,
    tracker: UsageTracker,
    *,
    task_prompt: str,
    answer: str,
    criteria: list[str],
) -> RubricResult:
    if not criteria:
        raise ValueError("rubric_eval requires at least one criterion")

    criteria_list = "\n".join(f"{i + 1}. {c}" for i, c in enumerate(criteria))
    system = RUBRIC_SYSTEM_TEMPLATE.format(criteria_list=criteria_list)
    prompt = f"Task: {task_prompt}\n\nCandidate answer:\n{answer}"
    resp = provider.generate([{"role": "user", "content": prompt}], model, system=system)
    tracker.record(resp)
    text = resp.text.strip()

    verdicts: dict[str, bool] = {}
    for i, criterion in enumerate(criteria):
        line_match = re.search(rf"{i + 1}\.\s*(PASS|FAIL)", text, re.IGNORECASE)
        verdicts[criterion] = bool(line_match) and line_match.group(1).upper() == "PASS"

    passed = sum(1 for v in verdicts.values() if v)
    score = passed / len(criteria)
    rationale = f"{passed}/{len(criteria)} criteria passed"

    return RubricResult(method="rubric", score=score, rationale=rationale, criteria_results=verdicts)


# --------------------------------------------------------------------------
# Pairwise comparison (A/B judge - for comparing two patterns/providers
# head-to-head on the same task, not scoring either in isolation)
# --------------------------------------------------------------------------

PAIRWISE_SYSTEM = (
    "You are an impartial evaluator comparing two candidate answers to the same task. Reply "
    "with EXACTLY one line: 'WINNER: A', 'WINNER: B', or 'WINNER: TIE', followed on a new line "
    "by 'RATIONALE: <one sentence>'."
)


@dataclass
class PairwiseResult:
    winner: str  # "a", "b", or "tie"
    rationale: str
    raw_text: str


def pairwise_eval(
    provider: Provider,
    model: str,
    tracker: UsageTracker,
    *,
    task_prompt: str,
    answer_a: str,
    answer_b: str,
    system: str = PAIRWISE_SYSTEM,
) -> PairwiseResult:
    prompt = f"Task: {task_prompt}\n\nCandidate A:\n{answer_a}\n\nCandidate B:\n{answer_b}"
    resp = provider.generate([{"role": "user", "content": prompt}], model, system=system)
    tracker.record(resp)
    text = resp.text.strip()

    winner_match = re.search(r"WINNER:\s*(A|B|TIE)", text, re.IGNORECASE)
    winner = winner_match.group(1).lower() if winner_match else "tie"  # unparseable -> no verdict, not a fabricated one

    rationale_match = _RATIONALE_RE.search(text)
    rationale = rationale_match.group(1).strip() if rationale_match else text

    return PairwiseResult(winner=winner, rationale=rationale, raw_text=text)
