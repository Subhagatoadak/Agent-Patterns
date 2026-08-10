# 06 - Orchestrator-Worker

**Pattern:** one fixed planner role (Orchestrator) that never solves tasks
itself. It explicitly decomposes the task into named subtasks
(`ASSIGN <n>: <subtask>`), dispatches each to a worker, collects the
reports directly, and synthesizes the final answer itself.

Contrast with `01-agent-swarm`:

| | Orchestrator-worker | Agent swarm |
|---|---|---|
| Roles | Fixed: Orchestrator vs Worker | Homogeneous: any peer plays any role |
| Single-step tasks | Still delegated to one named worker | Entry member just answers directly |
| Result routing | Worker reports directly to Orchestrator | Worker posts to a shared blackboard |
| Synthesis | Always done by the Orchestrator | Done by whichever peer reads the blackboard |

This makes orchestrator-worker strictly hierarchical and predictable, at
the cost of always paying at least one delegation round-trip - even
`reasoning`/`tool_use` tasks that a single agent could solve directly.

## How it works (`agent.py`)

1. **Orchestrator** reads the task and emits `ASSIGN <n>: <subtask>` lines
   (one worker per subtask; a single line if the task doesn't split).
2. Each **Worker** gets only its own subtask (fresh context, no visibility
   into the others) and solves it with tools if useful.
3. **Orchestrator** (a second call, same role) reads every worker's report
   and produces the final answer - always, even for one worker, so every
   run follows the same Orchestrator -> Worker(s) -> Orchestrator path.

`num_agent_messages` counts both directions per worker (dispatch + report)
- compare against `01-agent-swarm`'s one-way blackboard post to see the
messaging cost of explicit two-way dispatch vs. shared-state coordination.

## What to expect

Because delegation is mandatory, `reasoning`/`tool_use` tasks should show
this pattern's `latency_s`/`cost_usd` sitting strictly above the baseline
and (usually) above the swarm's for the same `success_rate` - that gap
*is* the fixed hierarchy's overhead. `research`/`coordination` tasks are
where a predictable decomposition can pay that overhead back.

## Run it

```bash
cd patterns/06-orchestrator-worker
python benchmark.py --providers anthropic openai gemini --repeats 3
python benchmark.py --dry-run
```
