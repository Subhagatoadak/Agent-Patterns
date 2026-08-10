# Agent-Patterns

A testbed for benchmarking agentic architecture patterns - single agent,
agent swarm, agent mesh, MCP, A2A, agentic memory, orchestrator-worker -
across multiple LLM providers, with a shared KPI framework so the
patterns and the providers are both genuinely comparable.

Every pattern lives in its own folder under `patterns/`, is implemented
once on top of a common provider-agnostic interface, and is benchmarked
against the same shared task suite. Nothing in this repo fakes a
benchmark result: every provider adapter makes a real API call, and the
only simulated mode (`--dry-run`) is clearly separated from real results
and used purely to sanity-check wiring offline (see
[docs/METHODOLOGY.md](docs/METHODOLOGY.md)).

## Patterns

| Folder | Pattern | What it isolates |
|---|---|---|
| [`00-single-agent-baseline`](patterns/00-single-agent-baseline) | Single agent, plain tool-use loop | The comparison anchor every other pattern is measured against |
| [`01-agent-swarm`](patterns/01-agent-swarm) | Decentralized, homogeneous peers + shared blackboard | Coordination without a fixed hierarchy |
| [`02-agent-mesh`](patterns/02-agent-mesh) | Specialized peers, direct agent-decided messaging | Dynamic peer routing between specialized roles |
| [`03-mcp`](patterns/03-mcp) | Tools served over a real [MCP](https://modelcontextprotocol.io) server | Protocol cost of decoupling tools from the agent process |
| [`04-a2a`](patterns/04-a2a) | Two agents over the real [A2A protocol](https://a2a-protocol.org/) | Protocol cost of two independently-deployed agents collaborating |
| [`05-agentic-memory`](patterns/05-agentic-memory) | Persistent disk-backed memory, write/reset/recall | Recall via retrieval vs. in-context attention |
| [`06-orchestrator-worker`](patterns/06-orchestrator-worker) | Fixed planner explicitly dispatching to named workers | Cost of a mandatory, predictable hierarchy |

Each folder is self-contained: `agent.py` (the pattern's logic),
`benchmark.py` (CLI entry point), `README.md` (architecture + what to
expect), and `results/` (where benchmark output lands).

## KPIs

Every pattern run produces the same `RunMetrics` record - success rate,
score, latency (mean/p50/p95/stdev), tokens, cost, tool calls, agents
used, and inter-agent coordination messages - so patterns are comparable
to each other, not just providers to each other. Full definitions and how
to read them: [docs/KPIS.md](docs/KPIS.md).

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# fill in ANTHROPIC_API_KEY / OPENAI_API_KEY / GOOGLE_API_KEY,
# and/or point OLLAMA_HOST at a running local Ollama daemon

# Run one pattern:
cd patterns/00-single-agent-baseline
python benchmark.py --providers anthropic openai --repeats 3

# Or run every pattern and generate the cross-pattern comparison report:
cd ../..
python scripts/run_all_benchmarks.py --providers anthropic openai --repeats 3
python scripts/generate_report.py
```

`scripts/generate_report.py` writes `reports/comparison.md` and
`reports/comparison.csv`, aggregated with `common/kpis.aggregate` across
every `(pattern, provider, model)` cell.

### Sanity-checking without API keys

Every `benchmark.py` (and `scripts/run_all_benchmarks.py`) accepts
`--dry-run`, which runs the pattern's actual control flow against
`common.harness.DryRunProvider` - zero network calls, but every other part
of the pattern (subprocess servers, protocol round-trips, tool execution,
memory persistence) still runs for real:

```bash
python scripts/run_all_benchmarks.py --dry-run
pytest tests/   # unit tests + a dry-run smoke test per pattern
```

Dry-run output is written to a separate `results/dry-run/` path and
stamped `"mode": "dry_run"` - `generate_report.py` ignores it unless you
pass `--include-dry-run`, so it can never be mistaken for a real
benchmark result.

## Repo layout

```
common/            Shared framework every pattern builds on
  providers.py        Provider-agnostic LLM interface (Anthropic/OpenAI/Gemini/Ollama)
  tools.py             Shared toy tools (calculator, get_weather) + the tool-use loop
  tasks.py             Shared benchmark task suite + deterministic scorers
  kpis.py              RunMetrics, pricing table, aggregation
  harness.py           BenchmarkRunner + DryRunProvider (structural self-test double)
  results.py           Result persistence + comparison-table/report rendering
  cli.py               Shared argparse setup for every benchmark.py
docs/
  KPIS.md              What each KPI means and how to read a comparison
  METHODOLOGY.md        Task suite design, scoring approach, reproducibility notes
patterns/<NN-name>/   One self-contained folder per pattern (see table above)
scripts/
  run_all_benchmarks.py   Run every pattern's benchmark.py with the same CLI args
  generate_report.py       Aggregate results/*.json into reports/comparison.{md,csv}
tests/                 Unit tests (common/) + a dry-run smoke test per pattern
reports/               Generated comparison output (gitignored)
```

## Adding a new pattern

1. `mkdir patterns/NN-your-pattern && cp patterns/00-single-agent-baseline/{benchmark.py,README.md} patterns/NN-your-pattern/`
2. Write `agent.py` exposing `run_task(task: BenchmarkTask, provider: Provider, model: str) -> PatternResult` (see the contract documented at the top of `common/harness.py`).
3. Update `benchmark.py`'s `PATTERN_NAME` and import.
4. `python benchmark.py --dry-run` to validate wiring before spending real API calls.
