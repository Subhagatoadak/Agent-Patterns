"""MCP pattern: a single agent whose tools come from a real MCP server.

Unlike every other pattern (which calls `common/tools.py` functions
in-process), this agent never imports the tool implementations directly.
It spawns `server.py` as a subprocess, speaks the Model Context Protocol
over stdio to discover what tools exist (`list_tools`) and invoke them
(`call_tool`), and only ever sees tool schemas the server chose to expose.
This is what the pattern is actually benchmarking: the protocol round-trip
and dynamic tool discovery, not a smarter agent loop.

`num_agent_messages` counts MCP protocol round-trips (each `call_tool`),
distinct from `num_tool_calls`'s in-process baseline - it's the
cross-process coordination cost this pattern pays for tool decoupling.
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from common.harness import PatternResult
from common.providers import Provider, UsageTracker
from common.tasks import BenchmarkTask

SERVER_SCRIPT = Path(__file__).parent / "server.py"
MAX_TURNS = 5
SYSTEM_PROMPT = (
    "You are a helpful assistant connected to tools over the Model Context Protocol (MCP). "
    "Use them when they help you answer accurately, then give a concise final answer."
)


def _mcp_tool_to_unified(tool) -> dict:
    return {"name": tool.name, "description": tool.description or "", "parameters": tool.inputSchema}


async def _run_task_async(task: BenchmarkTask, provider: Provider, model: str) -> PatternResult:
    tracker = UsageTracker()
    num_tool_calls = 0
    server_params = StdioServerParameters(command=sys.executable, args=[str(SERVER_SCRIPT)])

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools_result = await session.list_tools()
            unified_tools = [_mcp_tool_to_unified(t) for t in tools_result.tools]

            messages: list[dict] = []
            seed_facts = task.metadata.get("seed_facts")
            if seed_facts:
                messages.append(
                    {"role": "user", "content": "Please remember the following for later: " + " ".join(seed_facts)}
                )
                messages.append({"role": "assistant", "content": "Understood."})
            messages.append({"role": "user", "content": task.prompt})

            final_answer = ""
            for _ in range(MAX_TURNS):
                resp = provider.generate(messages, model, tools=unified_tools, system=SYSTEM_PROMPT)
                tracker.record(resp)

                if resp.tool_calls:
                    messages.append({"role": "assistant", "content": resp.text, "tool_calls": resp.tool_calls})
                    for tc in resp.tool_calls:
                        call_result = await session.call_tool(tc.name, tc.arguments)
                        text_result = "".join(getattr(block, "text", str(block)) for block in call_result.content)
                        num_tool_calls += 1
                        messages.append({"role": "tool", "tool_call_id": tc.id, "name": tc.name, "content": text_result})
                    continue

                final_answer = resp.text
                break

    return PatternResult(
        final_answer=final_answer,
        tracker=tracker,
        num_tool_calls=num_tool_calls,
        num_agents_used=1,
        num_agent_messages=num_tool_calls,  # each MCP call_tool round-trip
        extra={"num_mcp_tools_discovered": len(unified_tools)},
    )


def run_task(task: BenchmarkTask, provider: Provider, model: str) -> PatternResult:
    return asyncio.run(_run_task_async(task, provider, model))
