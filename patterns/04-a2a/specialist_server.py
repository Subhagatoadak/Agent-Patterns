"""A real A2A (Agent2Agent protocol) server: the 'Specialist' peer.

Owns tools and (for memory tasks) any privately-seeded facts. Launched as a
subprocess by agent.py, one per benchmark task, configured entirely via
environment variables so each run gets a fresh, independently-deployed
agent process - the point of this pattern is exercising the real A2A wire
protocol (agent card discovery + JSON-RPC message/send over HTTP) between
two separate processes, not an in-process peer call like
`02-agent-mesh` uses.

Usage (normally spawned by agent.py, not run directly):
    A2A_PROVIDER=anthropic A2A_MODEL=claude-sonnet-4-5 A2A_PORT=9999 python specialist_server.py
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import uvicorn
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.apps import A2AStarletteApplication
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill
from a2a.utils import new_agent_text_message

from common.harness import DryRunProvider
from common.providers import get_provider
from common.providers import UsageTracker
from common.tools import run_tool_loop

PROVIDER_NAME = os.environ["A2A_PROVIDER"]
MODEL = os.environ["A2A_MODEL"]
PORT = int(os.environ.get("A2A_PORT", "9999"))
SEED_FACTS = json.loads(os.environ.get("A2A_SEED_FACTS", "[]"))
DRY_RUN = os.environ.get("A2A_DRY_RUN") == "1"

SYSTEM_PROMPT = (
    "You are the Specialist A2A agent. Answer only the specific question sent to you, "
    "concisely, using tools if they help. "
) + (
    "You were privately told the following: " + " ".join(SEED_FACTS)
    if SEED_FACTS
    else "You have no special prior context beyond what you're asked."
)


class SpecialistExecutor(AgentExecutor):
    """Bridges the A2A protocol to a plain provider.generate tool-use loop.

    The reply text is a small JSON envelope, not just the answer - see
    agent.py's `_parse_specialist_reply`. This is how usage/cost data makes
    it back across the process boundary: the A2A Message content is the
    only channel we use, deliberately, to keep this a faithful protocol
    round-trip rather than reaching into the subprocess some other way.
    """

    def __init__(self) -> None:
        # DRY_RUN keeps this a structural self-test (see common.harness.DryRunProvider):
        # the subprocess/HTTP/A2A round-trip is real, only the LLM call is faked, so
        # `--dry-run` never makes a network call anywhere in this pattern either.
        self.provider = DryRunProvider(PROVIDER_NAME) if DRY_RUN else get_provider(PROVIDER_NAME)

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        question = context.get_user_input()
        tracker = UsageTracker()
        messages = [{"role": "user", "content": question}]
        answer, num_tool_calls = run_tool_loop(self.provider, MODEL, messages, SYSTEM_PROMPT, tracker)
        envelope = {
            "answer": answer,
            "usage": {
                "input_tokens": tracker.input_tokens,
                "output_tokens": tracker.output_tokens,
                "latency_s": tracker.total_latency_s,
                "num_llm_calls": tracker.num_llm_calls,
                "num_tool_calls": num_tool_calls,
            },
        }
        await event_queue.enqueue_event(new_agent_text_message(json.dumps(envelope)))

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        raise NotImplementedError("Specialist agent does not support cancellation.")


def build_app() -> A2AStarletteApplication:
    skill = AgentSkill(
        id="answer_question",
        name="Answer a question",
        description="Answers a single question, using tools and any privately-held context if needed.",
        tags=["qa", "tools"],
    )
    agent_card = AgentCard(
        name="Specialist",
        description="Specialist peer agent with tools and private context, reachable over A2A.",
        url=f"http://127.0.0.1:{PORT}/",
        version="1.0.0",
        default_input_modes=["text"],
        default_output_modes=["text"],
        capabilities=AgentCapabilities(streaming=False),
        skills=[skill],
    )
    handler = DefaultRequestHandler(agent_executor=SpecialistExecutor(), task_store=InMemoryTaskStore())
    return A2AStarletteApplication(agent_card=agent_card, http_handler=handler)


if __name__ == "__main__":
    uvicorn.run(build_app().build(), host="127.0.0.1", port=PORT, log_level="warning")
