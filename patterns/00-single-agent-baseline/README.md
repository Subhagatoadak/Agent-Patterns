# 00 - Single-Agent Baseline

**Pattern:** one agent, one model, a plain tool-use loop (ReAct-style: call
tools until it has enough information, then answer). No decomposition, no
coordination, no persistent memory across sessions.

## Why it's here

Every other pattern in this repo adds structure - more agents, a
protocol, a memory store - on top of this same loop. Structure has a cost
(extra LLM calls, coordination messages, latency) and a benefit (higher
success on tasks that genuinely need decomposition or specialization). This
baseline is what "the cost/benefit is measured against" for every KPI in
`docs/KPIS.md`: if a fancier pattern doesn't beat this baseline's
`success_rate` or `mean_score` on a task category, its extra
`num_agents_used` / `num_agent_messages` / `cost_usd` bought nothing.

## How it works (`agent.py`)

1. Seed facts for memory tasks (see `common/tasks.py`) are stuffed into the
   conversation as an earlier turn - this baseline has no memory store, so
   "recall" here is really just in-context attention over the same window.
2. The task prompt is sent with the two tools in `common/tools.py`
   (`calculator`, `get_weather`) available.
3. If the model responds with tool calls, they're executed locally and fed
   back as `role: tool` messages; this repeats up to `MAX_TURNS` (5).
4. The first response with no tool calls is the final answer.

## Run it

```bash
cd patterns/00-single-agent-baseline
python benchmark.py --providers anthropic openai gemini --repeats 3
python benchmark.py --dry-run   # structural self-test, no network calls/cost
```

Results land in `results/00-single-agent-baseline_<timestamp>.json`. Runs
the full shared task suite (every category) since this is the comparison
anchor for all the others.
