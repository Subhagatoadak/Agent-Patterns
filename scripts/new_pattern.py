#!/usr/bin/env python3
"""Scaffold a new pattern folder: patterns/NN-name/{agent.py,benchmark.py,README.md,results/}.

Fills in the same boilerplate every existing pattern repeats by hand (the
sys.path shim, the `run_task` contract stub, the benchmark.py CLI wiring,
the README skeleton) so adding a pattern is one command instead of the
manual `mkdir + cp` steps in the root README's "Adding a new pattern"
section - which this script replaces as step 1.

Usage:
    python scripts/new_pattern.py 11 my-pattern "One-line description of what it isolates"
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

AGENT_TEMPLATE = '''"""{title}: {description}

TODO: contrast this pattern with its closest neighbors in patterns/ and
explain, in a few sentences, what architectural choice it isolates and why
that's a genuinely different tradeoff (not just a rename of an existing
pattern). See any existing patterns/*/agent.py docstring for the expected
level of detail.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from common.harness import PatternResult
from common.providers import Provider, UsageTracker
from common.tasks import BenchmarkTask
from common.tools import run_tool_loop

SYSTEM_PROMPT = (
    "TODO: write this agent's system prompt."
)


def run_task(task: BenchmarkTask, provider: Provider, model: str) -> PatternResult:
    tracker = UsageTracker()

    messages: list[dict] = []
    seed_facts = task.metadata.get("seed_facts")
    if seed_facts:
        messages.append(
            {{"role": "user", "content": "Please remember the following for later: " + " ".join(seed_facts)}}
        )
        messages.append({{"role": "assistant", "content": "Understood."}})
    messages.append({{"role": "user", "content": task.prompt}})

    final_answer, num_tool_calls = run_tool_loop(provider, model, messages, SYSTEM_PROMPT, tracker)

    return PatternResult(
        final_answer=final_answer,
        tracker=tracker,
        num_tool_calls=num_tool_calls,
        num_agents_used=1,
        num_agent_messages=0,
        extra={{}},
    )
'''

BENCHMARK_TEMPLATE = '''#!/usr/bin/env python3
"""Run the shared task suite against the {title} pattern.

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

PATTERN_NAME = "{folder_name}"


def main() -> None:
    parser = build_arg_parser(f"Benchmark: {{PATTERN_NAME}}")
    args = parser.parse_args()

    runner = BenchmarkRunner(PATTERN_NAME, run_task, Path(__file__).parent / "results")
    runner.run(
        providers=args.providers,
        tasks=TASK_SUITE,
        repeats=args.repeats,
        models=parse_model_overrides(args.model),
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
'''

README_TEMPLATE = """# {number} - {title}

**Pattern:** TODO - one or two sentences describing the architecture.

## Why it's here

TODO - what does this pattern isolate that the others don't? Compare
against `00-single-agent-baseline` and its nearest neighbor(s) in
`patterns/`.

## How it works (`agent.py`)

TODO - describe the flow, step by step.

## Run it

```bash
cd patterns/{folder_name}
python benchmark.py --providers anthropic openai gemini --repeats 3
python benchmark.py --dry-run   # structural self-test, no network calls/cost
```

Results land in `results/{folder_name}_<timestamp>.json`.
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("number", help="Two-digit pattern number, e.g. '11'.")
    parser.add_argument("name", help="kebab-case pattern name, e.g. 'tree-of-thought'.")
    parser.add_argument("description", help="One-line description of what the pattern isolates.")
    args = parser.parse_args()

    if not args.number.isdigit():
        parser.error(f"number must be numeric, got: {args.number!r}")

    folder_name = f"{args.number}-{args.name}"
    title = args.name.replace("-", " ").title()
    target = REPO_ROOT / "patterns" / folder_name

    if target.exists():
        parser.error(f"{target} already exists")

    (target / "results").mkdir(parents=True)
    (target / "results" / ".gitkeep").touch()

    (target / "agent.py").write_text(AGENT_TEMPLATE.format(title=title, description=args.description))
    (target / "benchmark.py").write_text(BENCHMARK_TEMPLATE.format(title=title, folder_name=folder_name))
    (target / "README.md").write_text(README_TEMPLATE.format(number=args.number, title=title, folder_name=folder_name))

    print(f"Scaffolded {target}")
    print("Next steps:")
    print(f"  1. Fill in the TODOs in {target}/agent.py, README.md")
    print(f"  2. cd {target} && python benchmark.py --dry-run")
    print("  3. Add a row for it to the pattern table in the root README.md")


if __name__ == "__main__":
    main()
