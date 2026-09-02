"""Benchmark harness: runs one pattern's agent code against the shared task
suite, across providers, and turns the results into RunMetrics.

Contract every pattern's agent.py must satisfy:

    def run_task(task: BenchmarkTask, provider: Provider, model: str) -> PatternResult

`PatternResult.tracker` must contain every `provider.generate(...)` call the
pattern made while solving `task` (agent code is responsible for calling
`tracker.record(resp)` after each generate call) - that is how the harness
computes latency/token/cost KPIs without needing to know the pattern's
internal control flow.
"""

from __future__ import annotations

import json
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

from common.kpis import RunMetrics, estimate_cost_usd
from common.providers import Provider, ProviderResponse, ToolCall, UsageTracker, get_provider, default_model_for
from common.tasks import BenchmarkTask


@dataclass
class PatternResult:
    final_answer: str
    tracker: UsageTracker
    num_tool_calls: int = 0
    num_agents_used: int = 1
    num_agent_messages: int = 0
    transcript: list = field(default_factory=list)
    extra: dict = field(default_factory=dict)


RunTaskFn = Callable[..., PatternResult]  # (task, provider, model) -> PatternResult


class DryRunProvider(Provider):
    """Structural self-test double - NOT a benchmark provider.

    Returns synthetic, clearly-labeled responses with zero network calls so
    a pattern's control flow (loop termination, tool-call parsing, message
    threading) can be sanity-checked without API keys. Results produced with
    this provider are written under results/dry-run/ and every record is
    stamped `"mode": "dry_run"` so they can never be mistaken for real
    benchmark data (see common/results.py write_results).
    """

    def __init__(self, wrapped_name: str):
        self.name = f"dryrun:{wrapped_name}"
        self._call_index = 0

    def generate(self, messages, model, *, tools=None, system=None, max_tokens=1024, temperature=0.2):
        self._call_index += 1
        latency = 0.001
        if tools and self._call_index == 1:
            tool = tools[0]
            dummy_args = {
                name: ("dry-run-value" if spec.get("type") == "string" else 0)
                for name, spec in tool.get("parameters", {}).get("properties", {}).items()
            }
            return ProviderResponse(
                text="",
                tool_calls=[ToolCall(id=str(uuid.uuid4()), name=tool["name"], arguments=dummy_args)],
                input_tokens=10,
                output_tokens=5,
                latency_s=latency,
                provider=self.name,
                model=model,
            )
        return ProviderResponse(
            text="[dry-run] structural self-test response, not a real model output.",
            tool_calls=[],
            input_tokens=10,
            output_tokens=5,
            latency_s=latency,
            provider=self.name,
            model=model,
        )


class BenchmarkRunner:
    def __init__(self, pattern_name: str, run_task_fn: RunTaskFn, results_dir: str | Path):
        self.pattern_name = pattern_name
        self.run_task_fn = run_task_fn
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(parents=True, exist_ok=True)

    def run(
        self,
        providers: list[str],
        tasks: list[BenchmarkTask],
        repeats: int = 1,
        models: Optional[dict[str, str]] = None,
        dry_run: bool = False,
    ) -> list[RunMetrics]:
        models = models or {}
        all_metrics: list[RunMetrics] = []

        for provider_name in providers:
            model = models.get(provider_name) or default_model_for(provider_name)
            try:
                provider: Provider = DryRunProvider(provider_name) if dry_run else get_provider(provider_name)
            except Exception as exc:  # missing credentials, bad SDK install, etc.
                print(f"[skip] provider={provider_name}: {exc}")
                continue

            for task in tasks:
                for run_index in range(repeats):
                    metric = self._run_once(provider, provider_name, model, task, run_index, dry_run)
                    all_metrics.append(metric)
                    status = "OK" if metric.success else ("ERR" if metric.error else "miss")
                    print(
                        f"[{self.pattern_name}] {provider_name}/{model} {task.id} "
                        f"run={run_index} -> {status} score={metric.score:.2f} "
                        f"latency={metric.latency_s:.2f}s"
                    )

        self._write(all_metrics, dry_run)
        return all_metrics

    def _run_once(
        self,
        provider: Provider,
        provider_name: str,
        model: str,
        task: BenchmarkTask,
        run_index: int,
        dry_run: bool,
    ) -> RunMetrics:
        start = time.monotonic()
        try:
            result = self.run_task_fn(task=task, provider=provider, model=model)
            score = float(task.scorer(result.final_answer))
            cost = 0.0 if dry_run else sum(
                estimate_cost_usd(provider_name, model, c.input_tokens, c.output_tokens)
                for c in result.tracker.calls
            )
            return RunMetrics(
                pattern=self.pattern_name,
                provider=provider_name,
                model=model,
                task_id=task.id,
                task_category=task.category,
                run_index=run_index,
                success=score >= 0.999,
                score=score,
                latency_s=result.tracker.total_latency_s,
                num_llm_calls=result.tracker.num_llm_calls,
                input_tokens=result.tracker.input_tokens,
                output_tokens=result.tracker.output_tokens,
                total_tokens=result.tracker.total_tokens,
                cost_usd=cost,
                num_tool_calls=result.num_tool_calls,
                num_agents_used=result.num_agents_used,
                num_agent_messages=result.num_agent_messages,
                # final_answer rides along in `extra` (RunMetrics has no dedicated field)
                # so scripts/evaluate_results.py can re-grade saved results post-hoc
                # without re-running the pattern.
                extra={**result.extra, "final_answer": result.final_answer},
            )
        except Exception as exc:
            return RunMetrics(
                pattern=self.pattern_name,
                provider=provider_name,
                model=model,
                task_id=task.id,
                task_category=task.category,
                run_index=run_index,
                success=False,
                score=0.0,
                latency_s=time.monotonic() - start,
                num_llm_calls=0,
                input_tokens=0,
                output_tokens=0,
                total_tokens=0,
                cost_usd=0.0,
                error=f"{type(exc).__name__}: {exc}",
            )

    def _write(self, metrics: list[RunMetrics], dry_run: bool) -> Path:
        from common.results import write_results

        subdir = self.results_dir / "dry-run" if dry_run else self.results_dir
        subdir.mkdir(parents=True, exist_ok=True)
        return write_results(metrics, subdir, pattern_name=self.pattern_name, mode="dry_run" if dry_run else "live")
