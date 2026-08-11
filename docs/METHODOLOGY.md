# Benchmark Methodology

## What's being compared

Two independent axes:

1. **Pattern** - the agent architecture (single-agent baseline,
   orchestrator-worker, agent swarm, agent mesh, MCP tool integration, A2A
   multi-agent protocol, agentic memory).
2. **Provider/model** - Anthropic, OpenAI, Gemini, or a local Ollama model.

Every pattern is implemented once, on top of the shared
`common/providers.Provider` interface, so swapping providers never requires
touching the pattern's logic. This is the whole point of the abstraction:
it isolates "does this architecture work" from "which model runs it."

## Task suite

All patterns draw from the same shared task list in `common/tasks.py`,
grouped by category (`reasoning`, `tool_use`, `research`, `coordination`,
`memory`). A pattern's `benchmark.py` typically runs the categories its
architecture is meant to help with, plus the `reasoning` baseline task so
you can see whether the pattern's overhead ever regresses a task a single
agent could have solved alone.

Scoring is deterministic (keyword/exact/numeric match implemented in
`common/tasks.py`) - no LLM-judge step. This keeps benchmark runs
reproducible and keeps judge cost/bias out of the KPI numbers. It's a
tradeoff: these scorers are stricter and less nuanced than an LLM judge
would be, so treat `score`/`success` as a floor on quality, not a full
rubric-graded evaluation.

## Running a benchmark

Each pattern folder is self-contained:

```bash
cd patterns/01-agent-swarm
python benchmark.py --providers anthropic openai --repeats 3
```

Common flags across every `benchmark.py` (see `common/harness.py`):

- `--providers` - which provider adapters to run (`anthropic openai gemini
  ollama`, any subset). A provider missing its API key is skipped with a
  `[skip]` log line, not silently faked.
- `--repeats` - how many times to repeat each task per provider (variance
  matters - see `latency_s_stdev` in the KPI doc).
- `--dry-run` - runs the pattern's control flow against
  `common.harness.DryRunProvider`, a structural self-test double that makes
  zero network calls. This validates that the agent loop terminates, tool
  calls parse, and messages thread correctly - it does **not** produce
  benchmark data. Dry-run output is written to a separate
  `results/dry-run/` path and stamped `"mode": "dry_run"` so it can never
  be aggregated into real results (`scripts/generate_report.py` ignores it
  by default).

Results land as timestamped JSON under each pattern's `results/` folder.

## Generating the comparison report

```bash
python scripts/run_all_benchmarks.py --providers anthropic openai --repeats 3
python scripts/generate_report.py
```

`generate_report.py` reads every `patterns/*/results/*.json` (live runs
only, unless `--include-dry-run` is passed), aggregates with
`common/kpis.aggregate`, and writes a markdown comparison table to
`reports/comparison.md` plus a raw CSV to `reports/comparison.csv`.

## Reproducibility notes

- `temperature` defaults to `0.2` in every provider adapter - low enough
  for reasonably repeatable scoring, non-zero because some vendor APIs
  don't guarantee determinism even at `temperature=0`.
- Pricing in `common/kpis.PRICING_PER_1M_TOKENS` is a point-in-time table,
  not a live lookup - update it when vendors change list prices, and treat
  `cost_usd` as an estimate.
- Ollama results depend entirely on local hardware and the model you've
  pulled (`ollama pull llama3.1`, etc.) - they are not comparable to hosted
  providers on latency, only useful as a "zero marginal cost" cost/quality
  reference point.
