#!/usr/bin/env python3
"""Re-grade saved benchmark results with an evaluation pattern from
common/evaluators.py, independent of the deterministic scorer that produced
RunMetrics.score (see docs/EVALUATION.md for what each method trades off).

This makes a REAL judge LLM call per graded run - same "no simulated data"
rule as everywhere else in this repo - so pick a judge provider with a real
API key and use --limit while iterating to control cost.

Usage:
    # Grade every saved result with an LLM-as-judge 0-10 score
    python scripts/evaluate_results.py --method llm_judge --judge-provider anthropic

    # Grade one pattern against a per-category rubric checklist
    python scripts/evaluate_results.py --method rubric --pattern 07-reflection --judge-provider anthropic

    # Head-to-head: does 09-debate-ensemble's answer beat the baseline's, task for task?
    python scripts/evaluate_results.py --method pairwise --pattern 09-debate-ensemble \\
        --baseline-pattern 00-single-agent-baseline --judge-provider anthropic
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from common.evaluators import llm_judge_eval, pairwise_eval, rubric_eval
from common.kpis import RunMetrics
from common.providers import UsageTracker, default_model_for, get_provider
from common.results import load_all_results
from common.tasks import get_task

# Default rubric criteria per task category (common/tasks.py TASK_SUITE) -
# deliberately independent phrasing from the deterministic scorers, so a
# rubric disagreement is informative rather than circular.
CATEGORY_RUBRICS: dict[str, list[str]] = {
    "reasoning": [
        "States a single, unambiguous final numeric or factual answer.",
        "That answer is correct for the task as stated.",
    ],
    "tool_use": [
        "The value(s) returned by the required tool are reflected in the final answer.",
        "The final answer is a direct, usable response to the question asked.",
    ],
    "research": [
        "Names a genuine benefit relevant to the topic.",
        "Names a genuine drawback relevant to the topic.",
        "Names a pattern that plausibly mitigates that drawback.",
    ],
    "coordination": [
        "Explicitly addresses a rollback strategy.",
        "Explicitly addresses a monitoring strategy.",
    ],
    "memory": ["Correctly recalls every fact the task asked it to recall."],
}
DEFAULT_RUBRIC = ["The answer directly and correctly addresses the task as stated."]


def _load_runs(patterns_dir: Path, pattern_filter: str | None) -> list[RunMetrics]:
    runs = load_all_results(patterns_dir, include_dry_run=False)
    if pattern_filter:
        runs = [r for r in runs if r.pattern == pattern_filter]
    # Older result files (written before common/harness.py started saving it)
    # won't have final_answer - skip them rather than crash on a KeyError.
    return [r for r in runs if "final_answer" in r.extra]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--method", choices=["llm_judge", "rubric", "pairwise"], required=True)
    parser.add_argument(
        "--judge-provider",
        required=True,
        help="Provider adapter to use AS THE JUDGE (independent of which provider produced the answers).",
    )
    parser.add_argument("--judge-model", default=None, help="Model override for the judge provider.")
    parser.add_argument("--pattern", default=None, help="Only evaluate runs from this pattern folder name.")
    parser.add_argument(
        "--baseline-pattern",
        default="00-single-agent-baseline",
        help="pairwise method only: compare --pattern's answers against this pattern's matching runs.",
    )
    parser.add_argument("--limit", type=int, default=None, help="Cap the number of runs evaluated (judge calls cost real tokens).")
    parser.add_argument("--out-dir", default=str(REPO_ROOT / "reports"))
    args = parser.parse_args()

    judge_provider = get_provider(args.judge_provider)
    judge_model = args.judge_model or default_model_for(args.judge_provider)
    tracker = UsageTracker()

    patterns_dir = REPO_ROOT / "patterns"
    runs = _load_runs(patterns_dir, args.pattern)
    if args.limit:
        runs = runs[: args.limit]
    if not runs:
        print("No matching results with a saved final_answer found. Run a pattern's benchmark.py first.")
        return

    rows: list[dict] = []

    if args.method == "pairwise":
        baseline_runs = _load_runs(patterns_dir, args.baseline_pattern)
        baseline_by_key = {(r.provider, r.model, r.task_id, r.run_index): r for r in baseline_runs}
        for r in runs:
            baseline = baseline_by_key.get((r.provider, r.model, r.task_id, r.run_index))
            if baseline is None or r.pattern == baseline.pattern:
                continue
            task = get_task(r.task_id)
            verdict = pairwise_eval(
                judge_provider,
                judge_model,
                tracker,
                task_prompt=task.prompt,
                answer_a=r.extra["final_answer"],
                answer_b=baseline.extra["final_answer"],
            )
            rows.append(
                {
                    "pattern_a": r.pattern,
                    "pattern_b": baseline.pattern,
                    "task_id": r.task_id,
                    "provider": r.provider,
                    "model": r.model,
                    "winner": verdict.winner,
                    "rationale": verdict.rationale,
                }
            )
    else:
        for r in runs:
            task = get_task(r.task_id)
            answer = r.extra["final_answer"]
            if args.method == "llm_judge":
                result = llm_judge_eval(judge_provider, judge_model, tracker, task_prompt=task.prompt, answer=answer)
            else:
                criteria = CATEGORY_RUBRICS.get(task.category, DEFAULT_RUBRIC)
                result = rubric_eval(judge_provider, judge_model, tracker, task_prompt=task.prompt, answer=answer, criteria=criteria)
            rows.append(
                {
                    "pattern": r.pattern,
                    "task_id": r.task_id,
                    "provider": r.provider,
                    "model": r.model,
                    "method": result.method,
                    "score": result.score,
                    "rationale": result.rationale,
                }
            )

    if not rows:
        print("Nothing to evaluate (pairwise: no matching baseline runs found for --pattern).")
        return

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / f"evaluation_{args.method}.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Evaluated {len(rows)} runs with method={args.method} (judge={args.judge_provider}/{judge_model}).")
    print(f"Judge cost: {tracker.num_llm_calls} calls, {tracker.total_tokens} tokens.")
    print(f"Wrote {csv_path}")


if __name__ == "__main__":
    main()
