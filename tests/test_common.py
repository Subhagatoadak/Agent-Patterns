"""Unit tests for the shared common/ framework (no network calls)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.kpis import RunMetrics, aggregate, estimate_cost_usd
from common.tasks import get_task
from common.tools import calculator, execute_tool, get_weather


def test_calculator_basic_arithmetic():
    assert calculator("(128 * 7) - 56") == "840"
    assert calculator("2 + 2") == "4"


def test_calculator_rejects_unsafe_input():
    result = calculator("__import__('os').system('echo pwned')")
    assert result.startswith("error:")


def test_get_weather_known_and_unknown_city():
    import json

    known = json.loads(get_weather("Paris"))
    assert known["temp_c"] == 18.0
    unknown = json.loads(get_weather("Nowhereville"))
    assert "temp_c" in unknown


def test_execute_tool_unknown_name():
    assert execute_tool("not_a_tool", {}).startswith("error:")


def test_task_scorers():
    reasoning_task = get_task("reasoning-01-arithmetic-word-problem")
    assert reasoning_task.scorer("The total is 195 boxes.") == 1.0
    assert reasoning_task.scorer("The total is 200 boxes.") == 0.0

    memory_task = get_task("memory-01-recall-preference")
    assert memory_task.scorer("Region: eu-west-1, Team: Nebula") == 1.0
    assert memory_task.scorer("Region: eu-west-1") == 0.5


def test_estimate_cost_usd_known_and_unknown_model():
    cost = estimate_cost_usd("anthropic", "claude-sonnet-4-5", 1_000_000, 1_000_000)
    assert cost == 18.00  # $3 input + $15 output per 1M tokens

    unknown = estimate_cost_usd("anthropic", "some-future-model", 1000, 1000)
    assert unknown != unknown  # NaN != NaN


def test_estimate_cost_usd_ollama_is_free():
    assert estimate_cost_usd("ollama", "llama3.1", 1_000_000, 1_000_000) == 0.0


def _make_run(success: bool, score: float, latency: float) -> RunMetrics:
    return RunMetrics(
        pattern="test-pattern",
        provider="anthropic",
        model="claude-sonnet-4-5",
        task_id="t1",
        task_category="reasoning",
        run_index=0,
        success=success,
        score=score,
        latency_s=latency,
        num_llm_calls=1,
        input_tokens=100,
        output_tokens=50,
        total_tokens=150,
        cost_usd=0.001,
    )


def test_aggregate_success_rate_and_latency():
    runs = [_make_run(True, 1.0, 1.0), _make_run(False, 0.0, 3.0)]
    agg = aggregate(runs)
    assert agg["n_runs"] == 2
    assert agg["success_rate"] == 0.5
    assert agg["mean_score"] == 0.5
    assert agg["latency_s_mean"] == 2.0
    assert agg["error_rate"] == 0.0


def test_aggregate_empty_returns_empty_dict():
    assert aggregate([]) == {}
