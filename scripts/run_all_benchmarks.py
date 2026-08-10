#!/usr/bin/env python3
"""Run every pattern's benchmark.py with the same CLI args.

Usage:
    python scripts/run_all_benchmarks.py --providers anthropic openai --repeats 3
    python scripts/run_all_benchmarks.py --dry-run
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PATTERNS_DIR = REPO_ROOT / "patterns"


def discover_benchmarks() -> list[Path]:
    return sorted(PATTERNS_DIR.glob("*/benchmark.py"))


def main() -> None:
    forwarded_args = sys.argv[1:]
    benchmarks = discover_benchmarks()
    if not benchmarks:
        print(f"No patterns/*/benchmark.py found under {PATTERNS_DIR}.")
        return

    failures = []
    for bench in benchmarks:
        pattern_name = bench.parent.name
        print(f"\n=== Running {pattern_name} ===")
        result = subprocess.run([sys.executable, bench.name, *forwarded_args], cwd=bench.parent)
        if result.returncode != 0:
            failures.append(pattern_name)

    print("\n=== Summary ===")
    for bench in benchmarks:
        name = bench.parent.name
        print(f"{name}: {'FAILED' if name in failures else 'ok'}")

    if failures:
        sys.exit(1)


if __name__ == "__main__":
    main()
