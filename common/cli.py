"""Shared argparse setup so every pattern's benchmark.py has an identical CLI."""

from __future__ import annotations

import argparse


def build_arg_parser(description: str) -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=description)
    p.add_argument(
        "--providers",
        nargs="+",
        default=["anthropic", "openai", "gemini", "ollama"],
        help="Provider adapters to run (subset of: anthropic openai gemini ollama). "
        "A provider missing its API key is skipped, not faked.",
    )
    p.add_argument("--repeats", type=int, default=1, help="Repetitions per (provider, task).")
    p.add_argument(
        "--model",
        action="append",
        default=[],
        metavar="PROVIDER=MODEL",
        help="Override the default model for a provider, e.g. --model anthropic=claude-opus-4-1. Repeatable.",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Structural self-test only (common.harness.DryRunProvider, zero network calls). "
        "Never treat this output as benchmark data - see docs/METHODOLOGY.md.",
    )
    return p


def parse_model_overrides(model_args: list[str]) -> dict[str, str]:
    out = {}
    for item in model_args:
        if "=" not in item:
            raise ValueError(f"--model must be PROVIDER=MODEL, got: {item!r}")
        k, v = item.split("=", 1)
        out[k] = v
    return out
