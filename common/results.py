"""Result persistence and cross-pattern report generation."""

from __future__ import annotations

import json
import time
from collections import defaultdict
from pathlib import Path

from common.kpis import RunMetrics, aggregate


def write_results(metrics: list["RunMetrics"], out_dir: Path, *, pattern_name: str, mode: str) -> Path:
    """Write one timestamped JSON file per benchmark run.

    Every record carries `"mode"` ("live" or "dry_run") so a dry-run
    self-test can never be silently aggregated into real benchmark KPIs -
    scripts/generate_report.py only reads mode == "live" files by default.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    path = out_dir / f"{pattern_name}_{ts}.json"
    payload = {
        "pattern": pattern_name,
        "mode": mode,
        "generated_at": ts,
        "runs": [m.to_dict() for m in metrics],
    }
    path.write_text(json.dumps(payload, indent=2, default=str))
    return path


def load_all_results(patterns_dir: Path, *, include_dry_run: bool = False) -> list[RunMetrics]:
    """Load every results/*.json file under patterns/*/results/ (and, if
    requested, patterns/*/results/dry-run/) into a flat list of RunMetrics."""
    runs: list[RunMetrics] = []
    globs = ["*/results/*.json"]
    if include_dry_run:
        globs.append("*/results/dry-run/*.json")
    for pattern in globs:
        for path in patterns_dir.glob(pattern):
            data = json.loads(path.read_text())
            for r in data["runs"]:
                r.pop("mode", None)  # not a RunMetrics field
                runs.append(RunMetrics(**r))
    return runs


def build_comparison_table(runs: list[RunMetrics]) -> list[dict]:
    """Group runs by (pattern, provider, model) and aggregate each group."""
    groups: dict[tuple[str, str, str], list[RunMetrics]] = defaultdict(list)
    for r in runs:
        groups[(r.pattern, r.provider, r.model)].append(r)

    rows = []
    for (pattern, provider, model), group in sorted(groups.items()):
        agg = aggregate(group)
        rows.append({"pattern": pattern, "provider": provider, "model": model, **agg})
    return rows


def render_markdown_table(rows: list[dict]) -> str:
    from tabulate import tabulate

    if not rows:
        return "_No results found. Run a pattern's benchmark.py first._\n"

    headers = [
        "pattern",
        "provider",
        "model",
        "n_runs",
        "success_rate",
        "mean_score",
        "latency_s_mean",
        "latency_s_p95",
        "tokens_mean",
        "cost_usd_total",
        "cost_usd_per_success",
        "num_agents_used_mean",
        "num_agent_messages_mean",
    ]
    table = [
        [
            r["pattern"],
            r["provider"],
            r["model"],
            r["n_runs"],
            f"{r['success_rate']:.0%}",
            f"{r['mean_score']:.2f}",
            f"{r['latency_s_mean']:.2f}",
            f"{r['latency_s_p95']:.2f}",
            f"{r['tokens_mean']:.0f}",
            f"${r['cost_usd_total']:.4f}",
            f"${r['cost_usd_per_success']:.4f}" if r["cost_usd_per_success"] != float("inf") else "n/a",
            f"{r['num_agents_used_mean']:.1f}",
            f"{r['num_agent_messages_mean']:.1f}",
        ]
        for r in rows
    ]
    return tabulate(table, headers=headers, tablefmt="github")
