# 05 - Agentic Memory

**Pattern:** one agent, but memory lives in a persistent, disk-backed
SQLite store instead of the conversation context window. This is the
pattern that isolates *whether an agent recognizes it needs to retrieve
something and does so*, independent of raw context-window recall.

## How it works (`agent.py`)

1. **Write session** (only runs if the task has seeded facts): a fresh
   conversation is told the facts and must call `remember(fact)` once per
   fact to persist them to `memory_store/store.db`.
2. The write session's context is then **thrown away entirely**.
3. **Answer session**: a brand new conversation gets only `task.prompt` -
   no seed facts, no memory of the write session. It has `recall(query)`
   and `remember(fact)` available alongside the usual `calculator`/
   `get_weather` tools, and must decide on its own whether it needs to
   call `recall` before it can answer.

Contrast with `00-single-agent-baseline`, which "recalls" seeded facts
only because they're still sitting in the same context window - that's
in-context attention, not memory. Here, information can only survive the
session boundary through the store.

## Reproducibility tradeoff

The store is namespaced by `(provider, model, task_id)` and cleared at the
start of every run, so repeated benchmark runs don't accumulate facts
across tasks or leak between providers being compared - if it did, later
runs would trivially "recall" everything and the KPI would stop measuring
anything. This makes the benchmark reproducible at the cost of realism: a
real deployment would use one persistent namespace per user/agent across
the agent's entire lifetime, not reset it per task. The persistence
mechanism itself (SQLite on disk, surviving process exit) is real and
exercised as-is - only the per-run namespace reset is a benchmarking
concession.

Retrieval is deterministic keyword-overlap scoring (`common` has no vector
store dependency) - good enough to test the write/recall *mechanism*
without adding an embeddings API call (and its own cost/latency) into
every KPI number for a pattern that isn't about retrieval quality.

## What to expect

`extra.num_recall_calls` in the raw results tells you whether the answer
session actually attempted retrieval - a low score with
`num_recall_calls == 0` on a `memory` task means the agent didn't
recognize it needed to look anything up, a distinct failure mode from
retrieving and still getting the wrong answer. Compare against
`01-agent-swarm`'s and `02-agent-mesh`'s memory-task scores, which fail
for a structurally different reason (seed facts never reach the
worker/peer that needs them at all).

## Run it

```bash
cd patterns/05-agentic-memory
python benchmark.py --providers anthropic openai gemini --repeats 3
python benchmark.py --dry-run
```
