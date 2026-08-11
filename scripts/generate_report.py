#!/usr/bin/env python3
"""Aggregate every pattern's results/*.json into one cross-pattern KPI report.

Usage:
    python scripts/generate_report.py
    python scripts/generate_report.py --include-dry-run
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from common.results import build_comparison_table, load_all_results, render_markdown_table


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate the cross-pattern KPI comparison report.")
    parser.add_argument(
        "--include-dry-run",
        action="store_true",
        help="Also include dry-run (structural self-test) results. Off by default - "
        "dry-run data is not benchmark data, see docs/METHODOLOGY.md.",
    )
    parser.add_argument("--out-dir", default=str(REPO_ROOT / "reports"))
    args = parser.parse_args()

    runs = load_all_results(REPO_ROOT / "patterns", include_dry_run=args.include_dry_run)
    rows = build_comparison_table(runs)
    markdown = render_markdown_table(rows)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    md_path = out_dir / "comparison.md"
    md_path.write_text(f"# Agent Pattern Comparison\n\nSee docs/KPIS.md for what each column means.\n\n{markdown}\n")

    csv_path = out_dir / "comparison.csv"
    if rows:
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    print(markdown)
    print(f"\nWrote {md_path}" + (f" and {csv_path}" if rows else " (no CSV - no results found)"))


if __name__ == "__main__":
    main()
