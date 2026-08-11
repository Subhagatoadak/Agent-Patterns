#!/usr/bin/env python3
"""Run the shared task suite against the single-agent baseline.

Usage:
    python benchmark.py --providers anthropic openai --repeats 3
    python benchmark.py --dry-run          # structural self-test, no network calls
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from common.cli import build_arg_parser, parse_model_overrides
from common.harness import BenchmarkRunner
from common.tasks import TASK_SUITE

from agent import run_task

PATTERN_NAME = "00-single-agent-baseline"


def main() -> None:
    parser = build_arg_parser(f"Benchmark: {PATTERN_NAME}")
    args = parser.parse_args()

    runner = BenchmarkRunner(PATTERN_NAME, run_task, Path(__file__).parent / "results")
    runner.run(
        providers=args.providers,
        tasks=TASK_SUITE,  # baseline runs every category as the comparison anchor
        repeats=args.repeats,
        models=parse_model_overrides(args.model),
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
