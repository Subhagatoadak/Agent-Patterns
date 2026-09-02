#!/usr/bin/env python3
"""Generate patterns/*/notebook.ipynb - one interactive companion notebook
per pattern, built from a single shared template so all 11 stay structurally
consistent (same PatternDemo class, same sections, same safety defaults)
instead of drifting as hand-edited copies.

Every notebook is dry-run-safe by construction: Part 1 uses
common.harness.DryRunProvider (zero network calls, zero cost - the same
structural self-test every benchmark.py --dry-run already uses), and Part
2's real-provider call checks for an API key before spending anything,
printing a skip message instead of crashing if one isn't set. Nothing here
fakes a result - dry-run output is exactly what it is elsewhere in this
repo: clearly labeled, never aggregated into real KPI data (see
docs/METHODOLOGY.md).

03-mcp and 04-a2a call `run_task` through a background thread
(PatternDemo._call) because both use `asyncio.run()` internally, and
Jupyter's kernel already runs its own event loop - `asyncio.run()` raises
"cannot be called from a running event loop" if called directly from a
cell. A fresh thread has no event loop of its own, so it just works, with
no dependency on nest_asyncio or reaching into either pattern's private
async internals.

Usage:
    python scripts/generate_notebooks.py             # (re)generate every notebook, cells only
    python scripts/generate_notebooks.py --execute    # also execute each one in place (dry-run
                                                         cells only) so committed notebooks carry
                                                         real (dry-run-labeled) sample output
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import nbformat as nbf

REPO_ROOT = Path(__file__).resolve().parent.parent
PATTERNS_DIR = REPO_ROOT / "patterns"

KERNEL_NAME = "python3"  # generic - works with whatever kernel the user's Jupyter has for this venv


# (folder_name, heading, one_line_pattern, one_line_isolates, representative_task_id, needs_thread)
PATTERNS = [
    (
        "00-single-agent-baseline",
        "00 - Single-Agent Baseline",
        "Single agent, plain tool-use loop",
        "The comparison anchor every other pattern is measured against",
        "reasoning-01-arithmetic-word-problem",
        False,
    ),
    (
        "01-agent-swarm",
        "01 - Agent Swarm",
        "Decentralized, homogeneous peers + shared blackboard",
        "Coordination without a fixed hierarchy",
        "research-01-multi-fact-brief",
        False,
    ),
    (
        "02-agent-mesh",
        "02 - Agent Mesh",
        "Specialized peers, direct agent-decided messaging",
        "Dynamic peer routing between specialized roles",
        "coordination-01-plan-review",
        False,
    ),
    (
        "03-mcp",
        "03 - MCP",
        "Tools served over a real MCP server",
        "Protocol cost of decoupling tools from the agent process",
        "tool_use-02-calculator-chain",
        True,
    ),
    (
        "04-a2a",
        "04 - A2A",
        "Two agents over the real A2A protocol",
        "Protocol cost of two independently-deployed agents collaborating",
        "tool_use-01-weather-lookup",
        True,
    ),
    (
        "05-agentic-memory",
        "05 - Agentic Memory",
        "Persistent disk-backed memory, write/reset/recall",
        "Recall via retrieval vs. in-context attention",
        "memory-01-recall-preference",
        False,
    ),
    (
        "06-orchestrator-worker",
        "06 - Orchestrator-Worker",
        "Fixed planner explicitly dispatching to named workers",
        "Cost of a mandatory, predictable hierarchy",
        "research-01-multi-fact-brief",
        False,
    ),
    (
        "07-reflection",
        "07 - Reflection",
        "Actor + critic, iterative draft/critique/revise",
        "Cost/benefit of self-critique in isolation",
        "coordination-01-plan-review",
        False,
    ),
    (
        "08-router",
        "08 - Router",
        "Classify-then-dispatch to exactly one specialist",
        "Specialization-by-routing without decomposition",
        "tool_use-01-weather-lookup",
        False,
    ),
    (
        "09-debate-ensemble",
        "09 - Debate / Ensemble",
        "N independent agents + a judge picks the best",
        "Redundancy/self-consistency vs. one attempt",
        "reasoning-01-arithmetic-word-problem",
        False,
    ),
    (
        "10-rag",
        "10 - RAG (Retrieval-Augmented Generation)",
        "Automatic retrieve-then-generate from a pre-built corpus",
        "Retrieval vs. agentic memory vs. in-context recall",
        "memory-01-recall-preference",
        False,
    ),
]


def _md(text: str):
    return nbf.v4.new_markdown_cell(text)


def _code(text: str):
    return nbf.v4.new_code_cell(text)


def build_notebook(folder_name: str, heading: str, pattern: str, isolates: str, task_id: str, needs_thread: bool):
    setup_lines = [
        "import json",
        "import os",
        "import sys",
        "from concurrent.futures import ThreadPoolExecutor",
        "from pathlib import Path",
        "",
        "",
        "def _find_repo_root(start: Path) -> Path:",
        '    """Walk up from the kernel\'s cwd looking for the repo root - robust to',
        "    whichever cwd convention your Jupyter frontend uses (classic Notebook/Lab",
        "    default to this notebook's own directory; VS Code's Jupyter extension",
        '    often uses the workspace root instead)."""',
        "    for p in [start, *start.parents]:",
        '        if (p / "requirements.txt").exists() and (p / "common").is_dir():',
        "            return p",
        '    raise RuntimeError("Could not locate the Agent-Patterns repo root from this notebook\'s cwd.")',
        "",
        "",
        "REPO_ROOT = _find_repo_root(Path.cwd())",
        f'PATTERN_DIR = REPO_ROOT / "patterns" / "{folder_name}"',
        "for _p in (str(REPO_ROOT), str(PATTERN_DIR)):",
        "    if _p not in sys.path:",
        "        sys.path.insert(0, _p)",
        "",
        "from agent import run_task  # this pattern's logic - see agent.py",
        "from common.harness import BenchmarkRunner, DryRunProvider",
        "from common.kpis import aggregate",
        "from common.providers import default_model_for, get_provider",
        "from common.tasks import TASK_SUITE, get_task",
    ]

    class_lines = [
        "class PatternDemo:",
        f'    """Runs {folder_name} against one representative task three ways: a',
        "    zero-cost structural dry run, a real provider call, and the full shared",
        '    task suite with KPIs aggregated - see Part 1/2/3 below."""',
        "",
        "    def __init__(self, folder_name: str, task_id: str, needs_thread: bool):",
        "        self.folder_name = folder_name",
        "        self.task = get_task(task_id)",
        "        self.needs_thread = needs_thread",
        "",
        "    def _call(self, provider, model):",
    ]
    if needs_thread:
        class_lines += [
            "        # This pattern's agent.py uses asyncio.run() internally, and Jupyter's",
            "        # kernel already runs its own event loop - asyncio.run() would raise",
            '        # "cannot be called from a running event loop" if called directly from',
            "        # this cell. A fresh thread has no event loop of its own, so run_task's",
            "        # internal asyncio.run() just works there, unmodified.",
            "        with ThreadPoolExecutor(max_workers=1) as pool:",
            "            return pool.submit(run_task, self.task, provider, model).result()",
        ]
    else:
        class_lines += [
            "        return run_task(self.task, provider, model)",
        ]
    class_lines += [
        "",
        "    def dry_run(self):",
        '        """Part 1: common.harness.DryRunProvider - zero network calls, zero cost."""',
        '        return self._call(DryRunProvider("anthropic"), "dry-run-model")',
        "",
        '    def real_run(self, provider_name: str = "anthropic"):',
        '        """Part 2: a real provider call - skips itself if no API key is set,',
        '        rather than failing loudly or silently faking a response."""',
        '        env_key = f"{provider_name.upper()}_API_KEY"',
        '        if provider_name != "ollama" and not os.environ.get(env_key):',
        '            print(f"Set {env_key} in .env (see .env.example) to run this for real - skipping, no key found.")',
        "            return None",
        "        return self._call(get_provider(provider_name), default_model_for(provider_name))",
        "",
        '    def full_suite(self, providers=("anthropic",), repeats: int = 1):',
        '        """Part 3: the full shared task suite via the same BenchmarkRunner',
        "        benchmark.py uses, still against DryRunProvider - writes to",
        '        results/dry-run/ exactly like `benchmark.py --dry-run` does."""',
        '        runner = BenchmarkRunner(self.folder_name, run_task, PATTERN_DIR / "results")',
        "        metrics = runner.run(providers=list(providers), tasks=TASK_SUITE, repeats=repeats, dry_run=True)",
        "        return aggregate(metrics)",
        "",
        "",
        f'demo = PatternDemo("{folder_name}", "{task_id}", needs_thread={needs_thread})',
    ]

    cells = [
        _md(
            f"# {heading}\n\n"
            f"**Pattern:** {pattern}\n\n"
            f"**Isolates:** {isolates}\n\n"
            f"Full write-up: [`README.md`](README.md) &middot; pattern code: [`agent.py`](agent.py) "
            f"&middot; CLI benchmark runner: [`benchmark.py`](benchmark.py)\n\n"
            "This notebook is a companion for interactively exploring the pattern, not a "
            "replacement for `benchmark.py` - use `python benchmark.py --providers ... "
            "--repeats N` for a real, repeated benchmark run. `PatternDemo` below defaults "
            "to `common.harness.DryRunProvider` (zero network calls, zero cost, same "
            "structural self-test every `benchmark.py --dry-run` already uses) - nothing "
            "here spends a real API call until you explicitly opt in in Part 2."
        ),
        _md("## Setup"),
        _code("\n".join(setup_lines)),
        _md(
            "`PatternDemo` wraps this pattern's `run_task` for the three demo steps below."
            + (
                " It also runs `run_task` in a background thread for this pattern, since its "
                "`agent.py` uses `asyncio.run()` internally and Jupyter's kernel already runs "
                "its own event loop."
                if needs_thread
                else ""
            )
        ),
        _code("\n".join(class_lines)),
        _md(
            "## Part 1 - One task, structural dry run\n\n"
            "No API keys needed. This exercises the pattern's real control flow "
            "(decomposition, tool-call parsing, message threading, subprocess/protocol "
            "round-trips where the pattern uses them) against synthetic, clearly-labeled "
            "responses."
        ),
        _code(
            "result = demo.dry_run()\n\n"
            "print(\"task:\", demo.task.id)\n"
            "print(\"final_answer:\", result.final_answer)\n"
            "print(\"num_tool_calls:\", result.num_tool_calls)\n"
            "print(\"num_agents_used:\", result.num_agents_used)\n"
            "print(\"num_agent_messages:\", result.num_agent_messages)\n"
            "print(\"extra:\", result.extra)"
        ),
        _md(
            "## Part 2 - Run it for real\n\n"
            "Makes a real API call and costs real tokens - see `docs/METHODOLOGY.md`. "
            "Copy `.env.example` to `.env` at the repo root and fill in a key first; "
            "`real_run` skips itself with a message if it can't find one."
        ),
        _code(
            'real_result = demo.real_run("anthropic")  # anthropic | openai | gemini | ollama\n'
            "if real_result:\n"
            "    print(real_result.final_answer)"
        ),
        _md(
            "## Part 3 - Full task suite, dry run + KPIs\n\n"
            "Runs every task in `common.tasks.TASK_SUITE` through this pattern via the same "
            "`BenchmarkRunner` `benchmark.py` uses, still against `DryRunProvider` - this "
            "writes to `results/dry-run/` exactly like `python benchmark.py --dry-run` does, "
            "and `common.kpis.aggregate` rolls the runs up into the same summary KPIs the "
            "cross-pattern report uses (see `docs/KPIS.md`)."
        ),
        _code("print(json.dumps(demo.full_suite(), indent=2))"),
        _md(
            "## Next steps\n\n"
            f"- Real benchmark run across providers: `python benchmark.py --providers anthropic openai gemini --repeats 3` (from `patterns/{folder_name}/`)\n"
            "- Cross-pattern comparison: `python scripts/run_all_benchmarks.py` then `python scripts/generate_report.py` (from the repo root)\n"
            "- Full architecture write-up: [`README.md`](README.md)"
        ),
    ]

    nb = nbf.v4.new_notebook()
    nb.cells = cells
    nb.metadata["kernelspec"] = {"name": KERNEL_NAME, "display_name": "Python 3", "language": "python"}
    nb.metadata["language_info"] = {"name": "python"}
    return nb


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--execute", action="store_true", help="Execute each notebook in place after generating it (dry-run cells only).")
    parser.add_argument("--kernel", default=KERNEL_NAME, help="Jupyter kernel name to execute with (default: python3).")
    args = parser.parse_args()

    failures = []
    for folder_name, heading, pattern, isolates, task_id, needs_thread in PATTERNS:
        target = PATTERNS_DIR / folder_name / "notebook.ipynb"
        nb = build_notebook(folder_name, heading, pattern, isolates, task_id, needs_thread)
        nbf.write(nb, str(target))
        print(f"wrote {target}")

        if args.execute:
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "jupyter",
                    "nbconvert",
                    "--to",
                    "notebook",
                    "--execute",
                    "--inplace",
                    f"--ExecutePreprocessor.kernel_name={args.kernel}",
                    "--ExecutePreprocessor.timeout=120",
                    str(target),
                ],
                cwd=target.parent,
            )
            if result.returncode != 0:
                print(f"[FAILED] {target}")
                failures.append(folder_name)

    if failures:
        print(f"\n{len(failures)} notebook(s) failed to execute: {', '.join(failures)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
