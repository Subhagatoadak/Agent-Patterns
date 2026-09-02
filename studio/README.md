# Agent-Patterns Studio

A drag-and-drop visual builder (KNIME/SAS-Visual-style) for composing agent
graphs out of this repo's `common/` building blocks - Agent, Critic, Judge,
Retriever, Tool, Memory - and running them for real. This is not a mockup:
hitting **Run** executes the graph against `common/providers.py`,
`common/tools.py`, `common/critique.py`, and `common/retrieval.py` exactly
as `patterns/*/agent.py` does, streaming each block's live status/output
back to the canvas over a WebSocket. Toggle **Dry run** to exercise the
whole graph with `common.harness.DryRunProvider` instead - zero network
calls, zero cost, same structural-self-test contract every `benchmark.py
--dry-run` already uses.

```
studio/
  backend/     FastAPI app: node catalog + graph executor (Python, common/)
  frontend/    React + React Flow canvas (drag/wire/configure/run)
```

## Run it (Docker)

```bash
cp .env.example .env   # fill in provider keys - both services read this via env_file
docker compose up --build
```

Open `http://127.0.0.1:5173`. `docker-compose.yml` builds two services -
`studio-backend` (FastAPI, port 8420) and `studio-frontend` (Vite dev
server with hot reload, bind-mounted so host edits apply live, port 5173).
Edited `common/`/`studio/backend` Python files need a
`docker compose restart studio-backend` to take effect (no autoreload on
the Python side); frontend edits hot-reload automatically. See the root
[docker-compose.yml](../docker-compose.yml) for the also-available
`benchmarks` profile (runs any `scripts/`/pattern CLI command in the same
image, e.g. `docker compose --profile benchmarks run --rm benchmarks
python scripts/run_all_benchmarks.py --dry-run`).

## Run it (without Docker)

Two processes, both from the repo root:

```bash
# 1. Backend (reuses the repo's venv - see root README Quickstart)
source .venv/bin/activate
pip install -r requirements.txt   # adds fastapi/websockets if you haven't already
python studio/backend/main.py     # http://127.0.0.1:8420

# 2. Frontend (separate terminal)
cd studio/frontend
npm install
npm run dev                       # http://127.0.0.1:5173
```

Open `http://127.0.0.1:5173`. Copy `.env`/API keys into the same shell the
backend runs in (same `ANTHROPIC_API_KEY` etc. as everywhere else in this
repo) before turning off Dry run.

## Using it

1. Drag blocks from the left palette onto the canvas (or click an **Example**
   to load a ready-made graph: Reflection, Debate/Ensemble, RAG - the same
   architectures as `patterns/07-reflection`, `09-debate-ensemble`,
   `10-rag`, just visual).
2. Click a node to edit its settings in the right panel (provider/model,
   system prompt, corpus text, etc.).
3. Drag from a node's bottom handle to another node's top handle to wire
   them - a node's inputs are every upstream node's output, joined.
4. Every graph needs exactly one **Task Input** node and at least one
   **Output** node.
5. Hit **Run**. Each node highlights while running, then shows its output
   or error inline; the right panel shows the run's live log and final
   summary (final answer, LLM calls, tokens, latency).

## Block types -> `common/` code

| Block | Wraps |
|---|---|
| Task Input | n/a - the run's starting prompt |
| Agent | `common/tools.py` `run_tool_loop` (or a plain `provider.generate` if tools are off) |
| Critic | `common/critique.py` `critique` |
| Judge | `common/critique.py` `judge_select` |
| Retriever | `common/retrieval.py` `retrieve` over a corpus you type in |
| Tool Call | `common/tools.py` `execute_tool` directly, no LLM |
| Memory Write / Recall | an in-run corpus + `common/retrieval.py` `retrieve` (ephemeral - scoped to one run, unlike `patterns/05-agentic-memory`'s persistent SQLite store) |
| Output | marks which node's output is the run's final answer |

`studio/backend/engine.py` is the full dispatch table - every handler is a
few lines because it's just calling something that already exists in
`common/`. Adding a new block type to the studio means adding one entry to
`studio/backend/node_types.py` (the palette/config-form definition) and one
handler function in `engine.py` (what it actually does) - nothing on the
frontend needs to change, since the palette and config panel are both
generated from the node catalog the backend serves at `GET
/api/node-types`.

## What this deliberately doesn't do (yet)

- No loops/cycles - graphs are strictly DAGs (`engine._topo_sort` rejects
  cycles), so an iterative pattern like `07-reflection`'s multi-round
  revise loop is only representable here as one draft -> one critique, not
  N rounds. Fine for visualizing/exploring an architecture; use the actual
  `patterns/07-reflection/agent.py` for the real iterative benchmark.
- No save/load of graphs to disk yet - a session lives in the browser tab
  until you reload.
- Local dev tool only: the backend has open CORS and no auth. Don't deploy
  it as-is.
