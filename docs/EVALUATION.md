# Evaluation Patterns

This repo has two separate evaluation layers, and they answer different
questions:

1. **Deterministic scoring** (`common/tasks.py`) - what `RunMetrics.score`
   and `success` are computed from for every single benchmark run. Exact
   match / numeric match / keyword-overlap, no model in the loop. This is
   the ground truth the whole KPI framework (`docs/KPIS.md`) is built on,
   and it never changes based on which evaluation method you reach for
   below - it answers "did this run meet the task's pass/fail bar," cheaply
   and exactly reproducibly.
2. **Evaluation patterns** (`common/evaluators.py`, run via
   `scripts/evaluate_results.py`) - a second, optional, *qualitative* pass
   over already-collected results, for when "did it match the exact-match
   scorer" isn't the question you're asking. These make real judge LLM
   calls (same "no simulated data" rule as everywhere else in this repo)
   and cost real tokens, so they're a deliberate opt-in step, not something
   that runs automatically as part of `benchmark.py`.

## The four evaluation patterns

| Method | What it asks | Tradeoff |
|---|---|---|
| `deterministic_eval` | Does the answer exact/numeric/keyword-match the expected result? | Free, exact, reproducible - but rigid: a correct answer phrased unexpectedly scores 0. This is what `common/tasks.py` scorers already do; `deterministic_eval` just wraps that same scorer under the same `EvalResult` shape as the other three, so all four are interchangeable in `scripts/evaluate_results.py`. |
| `llm_judge_eval` | A second model grades one answer 0-10 with a rationale ("LLM-as-judge"). | Handles phrasing/nuance a deterministic scorer can't - but introduces judge cost, judge model bias (a judge tends to favor answers stylistically similar to its own outputs), and run-to-run variance. |
| `rubric_eval` | Grades one answer against an explicit checklist of pass/fail criteria instead of one holistic number. | More reproducible than a bare LLM-judge score (each criterion is an independent, narrower judgment call) at the cost of needing criteria written up front per task category - see `CATEGORY_RUBRICS` in `scripts/evaluate_results.py`. |
| `pairwise_eval` | A judge picks the better of two answers to the *same* task (A/B, not absolute). | Best for comparing two patterns/providers head-to-head on identical inputs - pairwise judgments are typically more reliable than two independent absolute scores, because the judge never has to invent an absolute scale. Only tells you which is better, not by how much. |

All four live in `common/evaluators.py` and share one calling convention:
`(provider, model, tracker, *, task_prompt, ...) -> EvalResult`-shaped
dataclass, and every LLM-based one records its call on the caller's
`UsageTracker` - same discipline the rest of this repo uses for
`num_llm_calls`/`cost_usd` accounting.

## Running an evaluation pass

Requires results already on disk (run a pattern's `benchmark.py` first -
`common/harness.py` now saves each run's `final_answer` into
`RunMetrics.extra` specifically so it can be re-graded later without
re-running the pattern):

```bash
# LLM-as-judge over every saved result
python scripts/evaluate_results.py --method llm_judge --judge-provider anthropic

# Rubric checklist, scoped to one pattern
python scripts/evaluate_results.py --method rubric --pattern 07-reflection --judge-provider anthropic

# Head-to-head: does 09-debate-ensemble beat the baseline, task for task?
python scripts/evaluate_results.py --method pairwise --pattern 09-debate-ensemble \
    --baseline-pattern 00-single-agent-baseline --judge-provider anthropic

# Bound judge spend while iterating
python scripts/evaluate_results.py --method llm_judge --judge-provider anthropic --limit 10
```

The judge provider/model is independent of whichever provider/model
produced the answers being graded - grading Anthropic-produced answers with
an OpenAI judge (or vice versa) is a legitimate way to reduce same-vendor
judge bias.

Output is written to `reports/evaluation_<method>.csv` - deliberately
separate from `reports/comparison.{md,csv}` (`scripts/generate_report.py`),
since evaluation-pattern output is a second, optional pass over the
deterministic KPI data, not a replacement for it.

## When to reach for which

- Iterating on task design, or need exactly reproducible pass/fail: stick
  with the deterministic scorer already wired into every `benchmark.py` -
  don't add judge cost you don't need.
- Suspect the deterministic scorer is too strict (e.g. a correct answer
  phrased differently than the scorer expects): spot-check with
  `llm_judge_eval` on the runs that scored 0 to see if that's really true.
- Need a defensible, semi-structured quality signal for a written report:
  `rubric_eval` - the per-criterion breakdown is easier to justify than one
  opaque 0-10 number.
- Comparing two specific patterns/providers on the same tasks: `pairwise_eval`
  beats running `llm_judge_eval` on each separately and comparing the
  scores - relative judgments are more reliable than two absolute ones.
