# 07 - Reflection

**Pattern:** one actor, one critic, iterating: draft -> critique -> revise,
up to `MAX_REVISE_ROUNDS` (2) times. No decomposition, no peers beyond the
critic - the entire pattern *is* the self-review loop.

## Why it's here

Contrast with `02-agent-mesh`'s Critic edge (one specialized peer among
three, and the Drafter can skip it entirely) and `06-orchestrator-worker`
(no self-review step at all): reflection isolates the actor-critic loop on
its own, so the KPI comparison shows exactly what iterative self-critique
costs and buys, with no decomposition or specialization mixed in. Compare
its `num_llm_calls` and `cost_usd` against `00-single-agent-baseline` -
every extra call here is spent purely on "did I get this right, and if not,
fix it," using `common/critique.critique`.

## How it works (`agent.py`)

1. The Actor produces a first-draft answer (tool loop, same mechanics as
   the baseline).
2. The Critic reviews the draft against the original task
   (`common/critique.critique`) and either approves it or returns concrete
   feedback.
3. If not approved, the Actor revises - with its own conversation history
   intact, so it's editing its first attempt, not starting cold - and the
   loop repeats.
4. The last draft produced is the final answer, whether or not it was ever
   explicitly approved (a real deployment times this loop out rather than
   looping forever).

`num_agents_used` is always `2` (Actor + Critic) regardless of round count;
`extra.num_revise_rounds` and `extra.approved` show how much of the budget
was actually spent per task/provider.

## Run it

```bash
cd patterns/07-reflection
python benchmark.py --providers anthropic openai gemini --repeats 3
python benchmark.py --dry-run   # structural self-test, no network calls/cost
```

Results land in `results/07-reflection_<timestamp>.json`.
