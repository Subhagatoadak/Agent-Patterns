"""Unit tests for the shared common/ framework (no network calls)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.critique import critique, judge_select
from common.evaluators import deterministic_eval, llm_judge_eval, pairwise_eval, rubric_eval
from common.harness import DryRunProvider
from common.kpis import RunMetrics, aggregate, estimate_cost_usd
from common.messaging import MessageLog, extract_after_prefix
from common.providers import UsageTracker
from common.retrieval import Document, retrieve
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


# --------------------------------------------------------------------------
# common/messaging.py
# --------------------------------------------------------------------------


def test_message_log_counts_and_renders():
    log = MessageLog()
    assert log.count == 0
    log.post("Worker-1", "the answer is 4", label="result")
    log.post("Aggregator", "synthesized answer", label="summary")
    assert log.count == 2
    rendered = log.render()
    assert "[Worker-1] result: the answer is 4" in rendered
    assert "[Aggregator] summary: synthesized answer" in rendered


def test_extract_after_prefix_present_and_absent():
    assert extract_after_prefix("DRAFT: hello world", "DRAFT:") == "hello world"
    assert extract_after_prefix("no prefix here", "DRAFT:") == "no prefix here"


# --------------------------------------------------------------------------
# common/retrieval.py
# --------------------------------------------------------------------------


def test_retrieve_ranks_by_keyword_overlap():
    corpus = [
        Document(id="a", text="The user's preferred deployment region is eu-west-1."),
        Document(id="b", text="The user's team name is Nebula."),
        Document(id="c", text="Unrelated fact about spaghetti."),
    ]
    results = retrieve(corpus, "what is the deployment region?", k=2)
    assert results
    assert results[0].id == "a"
    assert all(r.id != "c" for r in results)


def test_retrieve_empty_corpus_returns_empty():
    assert retrieve([], "anything", k=3) == []


# --------------------------------------------------------------------------
# common/critique.py and common/evaluators.py (structural - DryRunProvider,
# no network calls, just checking these never crash on an unparseable
# response and degrade to a sane default instead)
# --------------------------------------------------------------------------


def test_critique_structural_with_dry_run_provider():
    provider = DryRunProvider("test")
    tracker = UsageTracker()
    result = critique(provider, "test-model", tracker, task_prompt="2+2?", candidate_answer="4")
    assert isinstance(result.approved, bool)
    assert tracker.num_llm_calls == 1


def test_judge_select_structural_with_dry_run_provider():
    provider = DryRunProvider("test")
    tracker = UsageTracker()
    verdict = judge_select(provider, "test-model", tracker, task_prompt="2+2?", candidates=["4", "five"])
    assert 0 <= verdict.winner_index < 2
    assert tracker.num_llm_calls == 1


def test_deterministic_eval_matches_task_scorer():
    task = get_task("reasoning-01-arithmetic-word-problem")
    result = deterministic_eval(task, "The total is 195 boxes.")
    assert result.score == 1.0
    assert result.method == "deterministic"


def test_llm_judge_eval_structural_with_dry_run_provider():
    provider = DryRunProvider("test")
    tracker = UsageTracker()
    result = llm_judge_eval(provider, "test-model", tracker, task_prompt="2+2?", answer="4")
    assert 0.0 <= result.score <= 1.0
    assert tracker.num_llm_calls == 1


def test_rubric_eval_structural_with_dry_run_provider():
    provider = DryRunProvider("test")
    tracker = UsageTracker()
    result = rubric_eval(
        provider, "test-model", tracker, task_prompt="2+2?", answer="4", criteria=["Is correct.", "Is concise."]
    )
    assert 0.0 <= result.score <= 1.0
    assert set(result.criteria_results) == {"Is correct.", "Is concise."}


def test_pairwise_eval_structural_with_dry_run_provider():
    provider = DryRunProvider("test")
    tracker = UsageTracker()
    result = pairwise_eval(provider, "test-model", tracker, task_prompt="2+2?", answer_a="4", answer_b="five")
    assert result.winner in {"a", "b", "tie"}
    assert tracker.num_llm_calls == 1
