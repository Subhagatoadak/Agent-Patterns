"""Single-agent baseline: one ReAct-style tool-use loop, no coordination.

This is the comparison anchor for every other pattern in the repo. Every
multi-agent pattern's KPI delta against this baseline is its coordination
"tax" (worse latency/cost for the same success rate) or "dividend" (better
success rate that justifies the extra agents/messages) - see docs/KPIS.md.

Memory tasks are answered by stuffing the seed facts into the same context
window as an earlier turn, since this baseline has no persistent memory
store. Compare against patterns/05-agentic-memory, which recalls facts from
a store built in a *separate* prior session instead of the same context.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from common.harness import PatternResult
from common.providers import Provider, UsageTracker
from common.tasks import BenchmarkTask
from common.tools import TOOL_SCHEMAS, execute_tool

MAX_TURNS = 5
SYSTEM_PROMPT = (
    "You are a helpful, careful assistant. Use the available tools when they help you "
    "answer accurately. Once you have enough information, give a concise final answer "
    "and stop calling tools."
)


def run_task(task: BenchmarkTask, provider: Provider, model: str) -> PatternResult:
    tracker = UsageTracker()
    messages: list[dict] = []

    seed_facts = task.metadata.get("seed_facts")
    if seed_facts:
        messages.append(
            {"role": "user", "content": "Please remember the following for later: " + " ".join(seed_facts)}
        )
        messages.append({"role": "assistant", "content": "Understood, I'll remember that."})
    messages.append({"role": "user", "content": task.prompt})

    num_tool_calls = 0
    final_answer = ""

    for _ in range(MAX_TURNS):
        resp = provider.generate(messages, model, tools=TOOL_SCHEMAS, system=SYSTEM_PROMPT)
        tracker.record(resp)

        if resp.tool_calls:
            messages.append({"role": "assistant", "content": resp.text, "tool_calls": resp.tool_calls})
            for tc in resp.tool_calls:
                result = execute_tool(tc.name, tc.arguments)
                num_tool_calls += 1
                messages.append({"role": "tool", "tool_call_id": tc.id, "name": tc.name, "content": result})
            continue

        final_answer = resp.text
        break

    return PatternResult(
        final_answer=final_answer,
        tracker=tracker,
        num_tool_calls=num_tool_calls,
        num_agents_used=1,
        num_agent_messages=0,
        transcript=messages,
    )
