"""A2A pattern: an in-process 'Answerer' agent that can call out to a real,
separately-deployed 'Specialist' agent over the actual Agent2Agent (A2A)
protocol - agent card discovery (`/.well-known/agent-card.json`) followed
by a JSON-RPC `message/send` call over HTTP - instead of an in-process
peer call like `02-agent-mesh` uses.

Every `run_task` spawns a fresh `specialist_server.py` subprocess on a free
local port (mirroring how `03-mcp` spawns a fresh MCP server per task):
isolated, reproducible runs at the cost of subprocess startup latency,
which is an acceptable tradeoff for a benchmark harness.

`num_agent_messages` counts real A2A protocol messages (one Answerer ->
Specialist `message/send`, one Specialist -> Answerer response) - the
cross-process, cross-network coordination cost this pattern pays that
`02-agent-mesh`'s in-process peer call does not.
"""

from __future__ import annotations

import asyncio
import json
import os
import socket
import subprocess
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import httpx
from a2a.client import A2ACardResolver, A2AClient, create_text_message_object
from a2a.types import MessageSendParams, Role, SendMessageRequest
from a2a.utils import get_message_text

from common.harness import PatternResult
from common.providers import Provider, ProviderResponse, UsageTracker
from common.tasks import BenchmarkTask

SERVER_SCRIPT = Path(__file__).parent / "specialist_server.py"
ANSWERER_SYSTEM = (
    "You are the Answerer agent. You have NO tools and NO facts beyond this conversation. "
    "If you need external information, a computation, or a fact that might be privately known "
    "to a separate Specialist agent, reply with EXACTLY one line: 'ASK_SPECIALIST: <question>'. "
    "Otherwise, give your final answer directly - do not prefix it."
)
MAX_ASK_ROUNDS = 2
STARTUP_TIMEOUT_S = 15


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _wait_for_server(base_url: str, timeout_s: float) -> None:
    deadline = time.monotonic() + timeout_s
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        try:
            r = httpx.get(f"{base_url}/.well-known/agent-card.json", timeout=2.0)
            if r.status_code == 200:
                return
        except httpx.HTTPError as exc:
            last_error = exc
        time.sleep(0.2)
    raise RuntimeError(f"Specialist A2A server never came up at {base_url}: {last_error}")


async def _ask_specialist(base_url: str, question: str) -> tuple[str, dict]:
    async with httpx.AsyncClient(timeout=60.0) as httpx_client:
        resolver = A2ACardResolver(httpx_client=httpx_client, base_url=base_url)
        agent_card = await resolver.get_agent_card()
        client = A2AClient(httpx_client=httpx_client, agent_card=agent_card)

        message = create_text_message_object(role=Role.user, content=question)
        request = SendMessageRequest(id=uuid.uuid4().hex, params=MessageSendParams(message=message))
        response = await client.send_message(request)

        result = response.root.result  # SendMessageSuccessResponse.result: Message | Task
        raw_text = get_message_text(result) if hasattr(result, "parts") else str(result)

    try:
        envelope = json.loads(raw_text)
        return envelope["answer"], envelope.get("usage", {})
    except (json.JSONDecodeError, KeyError):
        return raw_text, {}


def run_task(task: BenchmarkTask, provider: Provider, model: str) -> PatternResult:
    tracker = UsageTracker()
    is_dry_run = provider.name.startswith("dryrun:")
    wrapped_provider_name = provider.name.split(":", 1)[1] if is_dry_run else provider.name

    port = _free_port()
    base_url = f"http://127.0.0.1:{port}"
    env = os.environ.copy()
    env["A2A_PROVIDER"] = wrapped_provider_name
    env["A2A_MODEL"] = model
    env["A2A_PORT"] = str(port)
    if is_dry_run:
        env["A2A_DRY_RUN"] = "1"
    seed_facts = task.metadata.get("seed_facts")
    if seed_facts:
        env["A2A_SEED_FACTS"] = json.dumps(seed_facts)

    proc = subprocess.Popen(
        [sys.executable, str(SERVER_SCRIPT)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    num_agent_messages = 0
    total_tool_calls = 0
    specialist_used = False
    final_answer = ""

    try:
        _wait_for_server(base_url, STARTUP_TIMEOUT_S)

        messages: list[dict] = [{"role": "user", "content": task.prompt}]
        text = ""
        for _ in range(MAX_ASK_ROUNDS + 1):
            resp = provider.generate(messages, model, system=ANSWERER_SYSTEM)
            tracker.record(resp)
            text = resp.text.strip()

            if text.startswith("ASK_SPECIALIST:"):
                question = text.split("ASK_SPECIALIST:", 1)[1].strip()
                num_agent_messages += 1  # Answerer -> Specialist (A2A message/send)
                specialist_used = True
                answer, usage = asyncio.run(_ask_specialist(base_url, question))
                num_agent_messages += 1  # Specialist -> Answerer (A2A response)
                total_tool_calls += usage.get("num_tool_calls", 0)
                if usage:
                    tracker.record(
                        ProviderResponse(
                            text=answer,
                            tool_calls=[],
                            input_tokens=usage.get("input_tokens", 0),
                            output_tokens=usage.get("output_tokens", 0),
                            latency_s=usage.get("latency_s", 0.0),
                            provider=f"{wrapped_provider_name}(specialist)",
                            model=model,
                        )
                    )
                messages.append({"role": "assistant", "content": text})
                messages.append({"role": "user", "content": f"[Specialist]: {answer}"})
                continue

            final_answer = text
            break
        else:
            final_answer = text
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()

    return PatternResult(
        final_answer=final_answer,
        tracker=tracker,
        num_tool_calls=total_tool_calls,
        num_agents_used=2 if specialist_used else 1,
        num_agent_messages=num_agent_messages,
        extra={"used_specialist": specialist_used},
    )
