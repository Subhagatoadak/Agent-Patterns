# 08 - Router

**Pattern:** a classifier agent (the Router) reads the task and dispatches
it *whole* to exactly one specialist out of a fixed set; the specialist's
answer is the final answer, with no synthesis step.

## Why it's here

Contrast with `06-orchestrator-worker` (always decomposes into one-or-more
subtasks and dispatches to N workers, then synthesizes a final answer from
their reports) and `01-agent-swarm` (any peer can decompose; workers are
interchangeable, not specialized): the router pattern never decomposes and
never synthesizes. It pays for exactly one extra classification call over
the baseline, and only wins when routing to the right specialist actually
beats a generalist on that task category. This isolates
specialization-by-routing as its own tradeoff, separate from
decomposition/hierarchy.

The Router only ever sees `task.prompt`, never `task.category` - it has to
infer the category the way a real router would, so a misroute here is a
genuine pattern failure, not a labeling artifact.

## Specialists

| Category | Specialist focus |
|---|---|
| `reasoning` | Direct, precise final answer |
| `tool_use` | Uses tools before answering |
| `research` | Explicitly addresses every distinct part of the task |
| `coordination` | Drafts, then explicitly self-reviews against the task's stated concerns |
| `memory` | Prioritizes recalling facts stated earlier in the conversation |

`FALLBACK_CATEGORY` (`reasoning`) is used whenever the Router's response is
unparseable or names an unknown category - `extra.router_response_valid`
flags when that fallback fired, and `extra.routed_correctly` compares the
Router's guess against the task's real category so misrouting is directly
visible in the results, not hidden inside a lower score.

## Run it

```bash
cd patterns/08-router
python benchmark.py --providers anthropic openai gemini --repeats 3
python benchmark.py --dry-run   # structural self-test, no network calls/cost
```

Results land in `results/08-router_<timestamp>.json`.
