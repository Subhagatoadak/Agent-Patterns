"""Structural smoke test: every pattern's benchmark.py must run cleanly in
--dry-run mode (common.harness.DryRunProvider - zero network calls) without
crashing. This does NOT validate benchmark quality/scores - see
docs/METHODOLOGY.md for why dry-run output is never treated as real KPI
data. It only catches wiring regressions (broken imports, control-flow
bugs, protocol mismatches) cheaply and offline.

Run with: pytest tests/test_patterns_dry_run.py -v
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
PATTERN_BENCHMARKS = sorted((REPO_ROOT / "patterns").glob("*/benchmark.py"))


@pytest.mark.parametrize("benchmark_path", PATTERN_BENCHMARKS, ids=lambda p: p.parent.name)
def test_pattern_dry_run(benchmark_path: Path) -> None:
    result = subprocess.run(
        [sys.executable, benchmark_path.name, "--providers", "anthropic", "--repeats", "1", "--dry-run"],
        cwd=benchmark_path.parent,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, (
        f"{benchmark_path.parent.name} dry-run failed:\nSTDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
    )

    dry_run_dir = benchmark_path.parent / "results" / "dry-run"
    produced = list(dry_run_dir.glob("*.json"))
    assert produced, f"{benchmark_path.parent.name} produced no dry-run results file"
    for f in produced:
        f.unlink()
    if dry_run_dir.exists() and not any(dry_run_dir.iterdir()):
        dry_run_dir.rmdir()
