"""A minimal, real MCP server exposing the shared toy tools over stdio.

Run standalone for debugging:
    python server.py

Normally this is spawned as a subprocess by agent.py via MCP's stdio
transport - the whole point of this pattern is exercising the actual
Model Context Protocol (tool discovery via `list_tools`, invocation via
`call_tool`, JSON-RPC over stdio) instead of calling Python functions
in-process like every other pattern does through `common/tools.py`.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from mcp.server.fastmcp import FastMCP

from common.tools import calculator as _calculator_impl
from common.tools import get_weather as _get_weather_impl

mcp = FastMCP("agent-patterns-tools")


@mcp.tool()
def calculator(expression: str) -> str:
    """Evaluate a basic arithmetic expression, e.g. '(128 * 7) - 56'."""
    return _calculator_impl(expression)


@mcp.tool()
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    return _get_weather_impl(city)


if __name__ == "__main__":
    mcp.run(transport="stdio")
