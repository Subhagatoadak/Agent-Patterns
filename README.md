# Agent-Patterns

## Multi-cloud architecture knowledge bank

Explore the [architecture knowledge bank](docs/architecture-bank/README.md): 36 GenAI architecture families with GCP, AWS and Azure deployment blueprints, SVG diagrams, trade-offs/gaps, database decisions, NFRs and governance frameworks. The existing executable agent patterns and benchmarks below remain unchanged.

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
| [`07-reflection`](patterns/07-reflection) | Actor + critic, iterative draft/critique/revise | Cost/benefit of self-critique in isolation |
| [`08-router`](patterns/08-router) | Classify-then-dispatch to exactly one specialist | Specialization-by-routing without decomposition |
| [`09-debate-ensemble`](patterns/09-debate-ensemble) | N independent agents + a judge picks the best | Redundancy/self-consistency vs. one attempt |
| [`10-rag`](patterns/10-rag) | Automatic retrieve-then-generate from a pre-built corpus | Retrieval vs. agentic memory vs. in-context recall |

Each folder is self-contained: `agent.py` (the pattern's logic),
`benchmark.py` (CLI entry point), `README.md` (architecture + what to
expect), `notebook.ipynb` (interactive walkthrough - see below), and
`results/` (where benchmark output lands).

### Notebooks

Every pattern folder has a `notebook.ipynb`: a `PatternDemo` class with
three cells - a zero-cost structural dry run, an opt-in real provider call,
and a full-suite run with KPIs aggregated. Dry-run by default, same as
`benchmark.py --dry-run`; nothing spends a real API call unless you run
Part 2 with a key set. All 11 are generated from one shared template:

```bash
jupyter lab   # or: code patterns/00-single-agent-baseline/notebook.ipynb

# after editing scripts/generate_notebooks.py's template, regenerate all 11:
python scripts/generate_notebooks.py --execute --kernel <your-kernel-name>
```

## KPIs

Every pattern run produces the same `RunMetrics` record - success rate,
score, latency (mean/p50/p95/stdev), tokens, cost, tool calls, agents
used, and inter-agent coordination messages - so patterns are comparable
to each other, not just providers to each other. Full definitions and how
to read them: [docs/KPIS.md](docs/KPIS.md).

Deterministic scoring is what those KPIs are built on, but it's not the
only way to judge answer quality: `common/evaluators.py` adds LLM-as-judge,
rubric-based, and pairwise-comparison evaluation as an optional second pass
over saved results (`scripts/evaluate_results.py`). See
[docs/EVALUATION.md](docs/EVALUATION.md) for what each evaluation pattern
trades off and when to reach for it.

## Visual studio

Prefer composing a graph by hand? [`studio/`](studio) is a drag-and-drop
canvas (React Flow) backed by a small FastAPI service that executes the
graph for real against the same `common/` code every pattern uses - Agent,
Critic, Judge, Retriever, Tool, Memory blocks you wire together and run,
with live per-node status/output and a Dry-run toggle. See
[studio/README.md](studio/README.md).

## Run with Docker

```bash
cp .env.example .env      # fill in provider keys
docker compose up --build # studio backend (:8420) + frontend (:5173)
```

`docker-compose.yml` also has a `benchmarks` profile for running any CLI
command (a pattern's `benchmark.py`, `scripts/run_all_benchmarks.py`,
`scripts/generate_report.py`, ...) in the same Python image without a
local venv:

```bash
docker compose --profile benchmarks run --rm benchmarks \
    python scripts/run_all_benchmarks.py --dry-run
```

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
  messaging.py         MessageLog (num_agent_messages tracking) + prefix-tag parsing
  critique.py          Shared critic/judge helpers (used by reflection, debate-ensemble)
  retrieval.py         Dependency-free keyword retriever (used by the RAG pattern)
  evaluators.py         Evaluation-pattern library: deterministic/llm-judge/rubric/pairwise
docs/
  KPIS.md              What each KPI means and how to read a comparison
  METHODOLOGY.md        Task suite design, scoring approach, reproducibility notes
  EVALUATION.md         Evaluation patterns: deterministic vs. LLM-judge vs. rubric vs. pairwise
patterns/<NN-name>/   One self-contained folder per pattern (see table above)
scripts/
  run_all_benchmarks.py   Run every pattern's benchmark.py with the same CLI args
  generate_report.py       Aggregate results/*.json into reports/comparison.{md,csv}
  evaluate_results.py      Re-grade saved results with an evaluation pattern (see docs/EVALUATION.md)
  new_pattern.py            Scaffold a new patterns/NN-name/ folder from a template
  generate_notebooks.py     (Re)generate every patterns/NN-name/notebook.ipynb from one template
tests/                 Unit tests (common/) + a dry-run smoke test per pattern
reports/               Generated comparison output (gitignored)
studio/                Drag-and-drop visual builder (React Flow + FastAPI) - see studio/README.md
Dockerfile              Shared Python image (studio backend + benchmarks) - see docker-compose.yml
docker-compose.yml       studio-backend + studio-frontend services, plus a `benchmarks` profile
```

## Adding a new pattern

1. `python scripts/new_pattern.py NN your-pattern "one-line description of what it isolates"` -
   scaffolds `patterns/NN-your-pattern/{agent.py,benchmark.py,README.md,results/}` from a
   template.
2. Fill in `agent.py`'s `run_task(task: BenchmarkTask, provider: Provider, model: str) ->
   PatternResult` (see the contract documented at the top of `common/harness.py`) - reuse
   `common/messaging.py`, `common/critique.py`, and `common/retrieval.py` where they fit
   instead of re-implementing message counting, critic/judge prompting, or keyword retrieval.
3. Fill in the README's TODOs, contrasting the new pattern against its closest neighbors.
4. `python benchmark.py --dry-run` to validate wiring before spending real API calls.
5. Add your pattern to the `PATTERNS` list in `scripts/generate_notebooks.py` and run
   `python scripts/generate_notebooks.py --execute --kernel <your-kernel-name>` to generate its
   `notebook.ipynb`.
5. Add a row for it to the pattern table at the top of this README.
