"""KPI data model, pricing table, and aggregation used by every pattern.

See docs/KPIS.md for the definition and rationale behind each metric. This
module only implements the mechanics: a per-run record (`RunMetrics`), a
cost calculator, and an aggregator that rolls many runs up into summary
statistics for a (pattern, provider, model) cell in the comparison report.
"""

from __future__ import annotations

import statistics
from dataclasses import dataclass, field, asdict
from typing import Optional


# --------------------------------------------------------------------------
# Pricing (USD per 1M tokens). Update as vendors change list prices - these
# are only used to compute the `cost_usd` KPI, never to gate a run.
# Last checked: 2026-08. Ollama is $0 because it runs on local compute.
# --------------------------------------------------------------------------

PRICING_PER_1M_TOKENS = {
    ("anthropic", "claude-sonnet-4-5"): {"input": 3.00, "output": 15.00},
    ("anthropic", "claude-opus-4-1"): {"input": 15.00, "output": 75.00},
    ("anthropic", "claude-haiku-4-5"): {"input": 1.00, "output": 5.00},
    ("openai", "gpt-4.1"): {"input": 2.00, "output": 8.00},
    ("openai", "gpt-4.1-mini"): {"input": 0.40, "output": 1.60},
    ("openai", "gpt-4o"): {"input": 2.50, "output": 10.00},
    ("gemini", "gemini-2.0-flash"): {"input": 0.10, "output": 0.40},
    ("gemini", "gemini-2.5-pro"): {"input": 1.25, "output": 10.00},
    ("ollama", "*"): {"input": 0.0, "output": 0.0},
}


def estimate_cost_usd(provider: str, model: str, input_tokens: int, output_tokens: int) -> float:
    rates = PRICING_PER_1M_TOKENS.get((provider, model))
    if rates is None:
        rates = PRICING_PER_1M_TOKENS.get((provider, "*"))
    if rates is None:
        return float("nan")  # unknown price: surface as NaN rather than silently guessing 0
    return (input_tokens / 1_000_000) * rates["input"] + (output_tokens / 1_000_000) * rates["output"]


# --------------------------------------------------------------------------
# Per-run record
# --------------------------------------------------------------------------


@dataclass
class RunMetrics:
    pattern: str
    provider: str
    model: str
    task_id: str
    task_category: str
    run_index: int

    success: bool
    score: float  # 0.0-1.0, task-specific rubric/exact-match score

    latency_s: float
    num_llm_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    cost_usd: float

    num_tool_calls: int = 0
    num_agents_used: int = 1
    num_agent_messages: int = 0  # inter-agent coordination messages (swarm/mesh/orchestrator/a2a)

    error: Optional[str] = None
    extra: dict = field(default_factory=dict)  # pattern-specific KPIs, e.g. memory_recall_accuracy

    def to_dict(self) -> dict:
        return asdict(self)


# --------------------------------------------------------------------------
# Aggregation
# --------------------------------------------------------------------------


def _pctile(values: list[float], p: float) -> float:
    if not values:
        return float("nan")
    s = sorted(values)
    k = (len(s) - 1) * p
    f, c = int(k), min(int(k) + 1, len(s) - 1)
    return s[f] if f == c else s[f] + (s[c] - s[f]) * (k - f)


def aggregate(runs: list[RunMetrics]) -> dict:
    """Roll a list of RunMetrics (usually: one (pattern,provider,model) cell) up
    into the summary KPIs shown in the comparison report."""
    if not runs:
        return {}

    n = len(runs)
    successes = [r for r in runs if r.success]
    latencies = [r.latency_s for r in runs]
    costs = [r.cost_usd for r in runs if r.cost_usd == r.cost_usd]  # drop NaN
    scores = [r.score for r in runs]
    tokens = [r.total_tokens for r in runs]

    success_rate = len(successes) / n
    total_cost = sum(costs)
    tokens_per_success = (sum(tokens) / len(successes)) if successes else float("inf")
    cost_per_success = (total_cost / len(successes)) if successes else float("inf")

    return {
        "n_runs": n,
        "success_rate": success_rate,
        "mean_score": statistics.mean(scores),
        "latency_s_mean": statistics.mean(latencies),
        "latency_s_p50": _pctile(latencies, 0.5),
        "latency_s_p95": _pctile(latencies, 0.95),
        "latency_s_stdev": statistics.stdev(latencies) if n > 1 else 0.0,
        "tokens_mean": statistics.mean(tokens),
        "tokens_per_success": tokens_per_success,
        "cost_usd_total": total_cost,
        "cost_usd_per_success": cost_per_success,
        "num_llm_calls_mean": statistics.mean(r.num_llm_calls for r in runs),
        "num_tool_calls_mean": statistics.mean(r.num_tool_calls for r in runs),
        "num_agents_used_mean": statistics.mean(r.num_agents_used for r in runs),
        "num_agent_messages_mean": statistics.mean(r.num_agent_messages for r in runs),
        "error_rate": sum(1 for r in runs if r.error) / n,
    }
