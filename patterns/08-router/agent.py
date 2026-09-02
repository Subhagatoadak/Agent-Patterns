"""Router: a classifier agent picks exactly ONE specialist to hand the whole
task to, based on what the task looks like - not a fixed dispatch to every
worker.

Contrast with `06-orchestrator-worker` (always decomposes into one-or-more
subtasks and dispatches to N workers, then synthesizes their reports) and
`01-agent-swarm` (any peer can decompose; workers are interchangeable):
here there is no decomposition and no synthesis step. The Router reads the
task, classifies it into one of a fixed set of specialities, and the chosen
Specialist's answer *is* the final answer - a single dynamic dispatch, not
a hierarchy. This isolates the cost/benefit of specialization-by-routing:
you pay for exactly one extra classification call, and win only when
routing to the right specialist actually beats a generalist on that task
category (compare against `00-single-agent-baseline`).

The Router only ever sees the task prompt, never `task.category` - it has
to infer the category the same way a real router would, so a routing
mistake here is a genuine pattern failure, not a labeling artifact.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from common.harness import PatternResult
from common.messaging import MessageLog
from common.providers import Provider, UsageTracker
from common.tasks import BenchmarkTask
from common.tools import run_tool_loop

CATEGORIES = ["reasoning", "tool_use", "research", "coordination", "memory"]
FALLBACK_CATEGORY = "reasoning"

ROUTER_SYSTEM = (
    "You are a Router that classifies an incoming task into exactly one category so it can be "
    f"handed to the right specialist. Valid categories: {', '.join(CATEGORIES)}. Respond with "
    "EXACTLY one line: 'CATEGORY: <category>'."
)

SPECIALIST_SYSTEMS = {
    "reasoning": (
        "You are the Reasoning Specialist. Work through the task carefully and give a precise, "
        "direct final answer."
    ),
    "tool_use": (
        "You are the Tool-Use Specialist. Use the available tools to compute or look up "
        "whatever the task needs before giving your final answer."
    ),
    "research": (
        "You are the Research Specialist. Produce a well-structured answer that explicitly "
        "addresses every distinct part of the task."
    ),
    "coordination": (
        "You are the Coordination Specialist. Draft an answer, then explicitly self-review it "
        "against every concern the task raises, and give a final answer that addresses all of "
        "them."
    ),
    "memory": (
        "You are the Memory Specialist. Carefully recall any facts stated earlier in this "
        "conversation before answering - they are likely required."
    ),
}

_CATEGORY_RE = re.compile(r"CATEGORY:\s*(\w+)", re.IGNORECASE)


def _classify(provider: Provider, model: str, tracker: UsageTracker, task_prompt: str) -> tuple[str, bool]:
    resp = provider.generate([{"role": "user", "content": task_prompt}], model, system=ROUTER_SYSTEM)
    tracker.record(resp)
    match = _CATEGORY_RE.search(resp.text)
    category = match.group(1).lower() if match else ""
    if category in CATEGORIES:
        return category, True
    return FALLBACK_CATEGORY, False  # unparseable/unknown category -> generalist fallback, not a crash


def run_task(task: BenchmarkTask, provider: Provider, model: str) -> PatternResult:
    tracker = UsageTracker()
    log = MessageLog()

    predicted_category, valid = _classify(provider, model, tracker, task.prompt)
    log.post("Router", f"routed to {predicted_category} specialist", label="dispatch")

    specialist_system = SPECIALIST_SYSTEMS[predicted_category]
    messages: list[dict] = []
    seed_facts = task.metadata.get("seed_facts")
    if seed_facts:
        messages.append(
            {"role": "user", "content": "Please remember the following for later: " + " ".join(seed_facts)}
        )
        messages.append({"role": "assistant", "content": "Understood."})
    messages.append({"role": "user", "content": task.prompt})

    final_answer, num_tool_calls = run_tool_loop(provider, model, messages, specialist_system, tracker)
    log.post(f"{predicted_category.title()} Specialist", final_answer, label="report")

    return PatternResult(
        final_answer=final_answer,
        tracker=tracker,
        num_tool_calls=num_tool_calls,
        num_agents_used=2,  # Router + one Specialist
        num_agent_messages=log.count,
        extra={
            "predicted_category": predicted_category,
            "actual_category": task.category,
            "routed_correctly": predicted_category == task.category,
            "router_response_valid": valid,
        },
    )
