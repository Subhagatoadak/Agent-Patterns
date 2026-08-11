# KPI Definitions

Every pattern's `benchmark.py` produces the same `RunMetrics` record
(defined in [`common/kpis.py`](../common/kpis.py)) for every `(pattern,
provider, model, task)` combination it runs. This is what makes the
patterns comparable to each other, not just the providers.

## Per-run fields

| Field | Meaning |
|---|---|
| `success` | `True` iff the task's deterministic scorer returned `1.0` (fully correct). |
| `score` | `0.0-1.0` partial-credit score from the task's scorer (see `common/tasks.py`). Use this instead of `success` when a task allows partial credit. |
| `latency_s` | Wall-clock seconds summed across every LLM call the pattern made to solve the task. For multi-agent patterns run agents concurrently, this is *work time*, not necessarily wall-clock time experienced by the user - see `num_agents_used` to interpret it. |
| `num_llm_calls` | Total model invocations across every agent involved. |
| `input_tokens` / `output_tokens` / `total_tokens` | Summed token usage across every LLM call. |
| `cost_usd` | `total_tokens` priced against `common/kpis.PRICING_PER_1M_TOKENS`. `NaN` if a model isn't in the pricing table yet (update the table, don't guess). |
| `num_tool_calls` | Total tool invocations across every agent. |
| `num_agents_used` | Distinct agent instances involved in solving the task. `1` for the single-agent baseline; `>1` for swarm/mesh/orchestrator/A2A. |
| `num_agent_messages` | Inter-agent coordination messages (NOT LLM calls) - e.g. a swarm worker posting a result to the shared queue, or a mesh peer messaging another peer. This is the **coordination overhead** signal: patterns that spend a lot of messages moving state around, rather than doing task work, will show a high `num_agent_messages` relative to `num_llm_calls`. |
| `error` | Exception string if the run crashed instead of producing an answer; `score`/`success` are `0`/`False` in that case. |
| `extra` | Pattern-specific KPIs that don't fit the generic schema, e.g. `memory_recall_accuracy` for the agentic-memory pattern, or `consensus_rounds` for agent-mesh. |

## Aggregate KPIs (per pattern x provider x model cell)

Computed by `common/kpis.aggregate()` and rendered by
`scripts/generate_report.py`:

- **success_rate** - fraction of runs fully correct. The headline
  "does this pattern actually work on this provider" number.
- **mean_score** - average partial credit; more forgiving/continuous than
  success_rate, useful for coordination/research tasks that are rarely
  either 100% right or 100% wrong.
- **latency_s_mean / p50 / p95 / stdev** - central tendency and tail
  latency, plus variance (a pattern that's fast on average but has a huge
  p95 is a bad interactive-UX tradeoff even if the mean looks good).
- **tokens_mean**, **tokens_per_success** - raw usage, and usage
  *normalized by outcome* (a pattern that burns 5x the tokens for the same
  success rate is 5x less token-efficient, even if its raw mean looks
  similar to a cheaper pattern that runs more retries).
- **cost_usd_total**, **cost_usd_per_success** - same idea in dollars.
  `cost_usd_per_success` is the fairest single number for "what does it
  cost to get one correct answer out of this pattern on this provider."
- **num_agents_used_mean**, **num_agent_messages_mean** - coordination
  footprint. Only meaningful above 1 for multi-agent patterns; use these to
  quantify the overhead a pattern pays for decomposition/coordination
  relative to the single-agent baseline.
- **error_rate** - fraction of runs that raised an exception rather than
  producing a scoreable answer (protocol/parsing failures, rate limits,
  malformed tool calls, etc.) - a reliability signal distinct from
  `success_rate`, which only judges runs that *did* complete.

## How to read a comparison

There is no single "winner" metric - the right tradeoff line depends on
the task category (see `common/tasks.py`: `reasoning`, `tool_use`,
`research`, `coordination`, `memory`). As a rule of thumb:

1. Start from `success_rate` / `mean_score` to filter out patterns that
   don't actually solve the task category.
2. Among those that succeed, compare `cost_usd_per_success` and
   `latency_s_p95` for the actual production tradeoff.
2. For multi-agent patterns, compare `num_agents_used_mean` /
   `num_agent_messages_mean` against the single-agent baseline's
   `latency_s_mean` and `cost_usd_per_success` to see whether decomposition
   actually paid for its own coordination overhead on that task category.
