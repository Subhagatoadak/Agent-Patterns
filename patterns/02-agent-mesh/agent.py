"""Agent mesh: specialized peers connected by direct, agent-decided edges.

Contrast with `01-agent-swarm` (homogeneous peers, coordination via a
shared blackboard) and `06-orchestrator-worker` (one fixed planner that
explicitly dispatches to and collects from workers). In a mesh:

  - Each peer has a distinct, specialized role (Drafter / Researcher /
    Critic) with its own system prompt and its own capabilities (only the
    Researcher has tools; only the Researcher is told any seeded facts).
  - Peers message each other directly (Drafter <-> Researcher,
    Drafter <-> Critic) rather than posting to shared state.
  - *Which* edges actually get used, and how many times, is decided by the
    agents themselves at run time (the Drafter chooses whether to ask the
    Researcher anything at all), not scheduled by a central controller.

This makes memory/tool tasks a genuine test of the mesh: the Drafter has no
tools and no seeded facts, so it must recognize it needs to route a request
across the Drafter<->Researcher edge to solve them at all.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from common.harness import PatternResult
from common.providers import Provider, UsageTracker
from common.tasks import BenchmarkTask
from common.tools import run_tool_loop

DRAFTER_SYSTEM = (
    "You are the Drafter peer in a small agent mesh (edges: Drafter<->Researcher, "
    "Drafter<->Critic). You have NO tools and NO facts beyond this conversation. If you need "
    "external information, a computation, or a fact that might have been shared privately "
    "with your Researcher teammate, message them directly by replying with EXACTLY one line: "
    "'ASK_RESEARCHER: <your question>' and nothing else - do this before drafting if you are "
    "at all unsure. Otherwise, produce your best draft answer to the task, prefixed 'DRAFT: '."
)
RESEARCHER_SYSTEM_TEMPLATE = (
    "You are the Researcher peer in a small agent mesh. Answer only the specific question your "
    "Drafter teammate just sent you, concisely, using tools if they help. {seed_context}"
)
CRITIC_SYSTEM = (
    "You are the Critic peer in a small agent mesh. Review the Drafter's current draft against "
    "the original task. If it fully satisfies the task, reply with EXACTLY 'APPROVED'. "
    "Otherwise reply with 'REVISE: <concrete, actionable feedback>'."
)

MAX_ASK_ROUNDS = 2
MAX_REVISE_ROUNDS = 2


def _extract(text: str, prefix: str) -> str:
    return text.split(prefix, 1)[1].strip() if prefix in text else text.strip()


def run_task(task: BenchmarkTask, provider: Provider, model: str) -> PatternResult:
    tracker = UsageTracker()
    num_agent_messages = 0
    total_tool_calls = 0
    researcher_used = False

    seed_facts = task.metadata.get("seed_facts")
    seed_context = (
        "You were privately told the following: " + " ".join(seed_facts)
        if seed_facts
        else "You have no special prior context beyond what the Drafter asks you."
    )
    researcher_system = RESEARCHER_SYSTEM_TEMPLATE.format(seed_context=seed_context)

    drafter_messages: list[dict] = [{"role": "user", "content": f"Task: {task.prompt}"}]

    draft = ""
    last_text = ""
    for _ in range(MAX_ASK_ROUNDS + 1):
        resp = provider.generate(drafter_messages, model, system=DRAFTER_SYSTEM)
        tracker.record(resp)
        last_text = resp.text.strip()

        if last_text.startswith("ASK_RESEARCHER:"):
            question = _extract(last_text, "ASK_RESEARCHER:")
            num_agent_messages += 1  # Drafter -> Researcher
            researcher_used = True
            researcher_messages = [{"role": "user", "content": question}]
            r_answer, tool_calls = run_tool_loop(provider, model, researcher_messages, researcher_system, tracker)
            total_tool_calls += tool_calls
            num_agent_messages += 1  # Researcher -> Drafter
            drafter_messages.append({"role": "assistant", "content": last_text})
            drafter_messages.append({"role": "user", "content": f"[Researcher]: {r_answer}"})
            continue

        draft = _extract(last_text, "DRAFT:")
        break
    else:
        draft = last_text

    current_draft = draft
    for _ in range(MAX_REVISE_ROUNDS):
        critic_prompt = f"Original task: {task.prompt}\n\nDrafter's current draft:\n{current_draft}"
        c_resp = provider.generate([{"role": "user", "content": critic_prompt}], model, system=CRITIC_SYSTEM)
        tracker.record(c_resp)
        num_agent_messages += 1  # Drafter -> Critic (draft sent)
        c_text = c_resp.text.strip()

        if c_text.upper().startswith("APPROVED"):
            num_agent_messages += 1  # Critic -> Drafter (approval)
            break

        feedback = _extract(c_text, "REVISE:")
        num_agent_messages += 1  # Critic -> Drafter (feedback)
        drafter_messages.append(
            {
                "role": "user",
                "content": f"[Critic feedback]: {feedback}\nRevise your draft. Respond prefixed 'DRAFT: '.",
            }
        )
        resp = provider.generate(drafter_messages, model, system=DRAFTER_SYSTEM)
        tracker.record(resp)
        current_draft = _extract(resp.text.strip(), "DRAFT:")

    return PatternResult(
        final_answer=current_draft,
        tracker=tracker,
        num_tool_calls=total_tool_calls,
        num_agents_used=3 if researcher_used else 2,
        num_agent_messages=num_agent_messages,
        extra={"used_researcher_edge": researcher_used},
    )
