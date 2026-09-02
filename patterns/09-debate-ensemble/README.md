# 09 - Debate / Ensemble

**Pattern:** `NUM_DEBATERS` (3) agents independently solve the *same* task
with no shared context, then a judge picks the single best candidate answer
verbatim (`common/critique.judge_select`) - no synthesis, no rewriting.

## Why it's here

Contrast with `01-agent-swarm` (workers solve *different* subtasks, then an
aggregator writes a *new* synthesized answer) and `07-reflection` (one
agent iterating against feedback across turns, sequential not redundant):
here every debater sees an identical prompt, none see each other's answers,
and the final answer is exactly one debater's raw output, chosen by a
judge. This isolates the classic self-consistency/ensemble bet: does paying
for N redundant independent attempts plus one judgment call beat paying for
a single attempt (`00-single-agent-baseline`)? `num_agents_used` is always
`NUM_DEBATERS + 1`, so `cost_usd_per_success` against the baseline is the
number that tells you whether that bet paid off for a given
task category/provider.

Debaters run with independent, empty conversation histories - true
parallel-in-spirit redundancy, sequential here for reproducibility, same
tradeoff `01-agent-swarm`'s README documents for its workers.

## What to look at in results

- `extra.winner_index` / `extra.judge_reason` - which debater won and why,
  per run.
- Compare `mean_score` here against `00-single-agent-baseline`'s on the
  same task category: if they're statistically indistinguishable, the
  judge is spending real tokens without changing the outcome, which is
  itself an informative (negative) result.

## Run it

```bash
cd patterns/09-debate-ensemble
python benchmark.py --providers anthropic openai gemini --repeats 3
python benchmark.py --dry-run   # structural self-test, no network calls/cost
```

Results land in `results/09-debate-ensemble_<timestamp>.json`.
