# 01 - Agent Swarm

**Pattern:** decentralized, homogeneous agents. There is no fixed
orchestrator role - every LLM call in this pattern uses the same kind of
"swarm member" system prompt, and coordination happens by posting to a
shared blackboard rather than a central agent explicitly assigning and
collecting work (that's the orchestrator-worker pattern, see `../06-orchestrator-worker`).

## How it works (`agent.py`)

1. **Entry member** looks at the task. If it's a single indivisible step, it
   just answers it directly (with tools if useful). If it has independent
   sub-parts, it emits `SUBTASK:` lines instead of answering.
2. **Worker members** - one fresh, independent LLM call per subtask, each
   with *no shared conversation history* with the entry member or each
   other. This is the decentralization: workers don't inherit context, they
   only get their one assigned subtask.
3. Each worker posts its result to a shared **blackboard** (`num_agent_messages`
   counts these posts - it's the coordination-overhead signal, distinct from
   `num_llm_calls`).
4. A final swarm member reads the whole blackboard and synthesizes the
   answer.

## What to expect

- On `reasoning`/`tool_use` tasks (single indivisible step): the entry
  member just answers directly, so this pattern should perform ~identically
  to the baseline but is worth checking for consistency.
- On `research` tasks (independently decomposable): this is the pattern's
  intended niche - compare its `success_rate`/`latency_s` against baseline
  to see whether decomposition paid for its `num_agent_messages` overhead.
- On `memory` tasks: workers get **no** shared context, so seed facts given
  to the entry member typically don't reach a worker unless the entry
  member happened to answer directly instead of decomposing. A low score
  here is an expected, informative result about this pattern's blind spot,
  not a bug - compare against `../05-agentic-memory`.

## Run it

```bash
cd patterns/01-agent-swarm
python benchmark.py --providers anthropic openai gemini --repeats 3
python benchmark.py --dry-run
```
