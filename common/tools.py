"""Toy tool implementations shared by every pattern that needs tool-use.

Kept deterministic and dependency-free on purpose: the benchmark measures
how well each *pattern* drives tool calls, not how good a weather API is.
The MCP pattern (patterns/03-mcp) wraps this same logic behind a real MCP
server instead of calling these functions in-process, for protocol fidelity.
"""

from __future__ import annotations

import ast
import json
import operator


CALCULATOR_SCHEMA = {
    "name": "calculator",
    "description": "Evaluate a basic arithmetic expression, e.g. '(128 * 7) - 56'.",
    "parameters": {
        "type": "object",
        "properties": {"expression": {"type": "string", "description": "Arithmetic expression to evaluate."}},
        "required": ["expression"],
    },
}

_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
    ast.Pow: operator.pow,
}


def _safe_eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_safe_eval(node.left), _safe_eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_safe_eval(node.operand))
    raise ValueError(f"Unsupported expression node: {ast.dump(node)}")


def calculator(expression: str) -> str:
    try:
        tree = ast.parse(expression, mode="eval")
        return str(_safe_eval(tree.body))
    except Exception as exc:
        return f"error: could not evaluate '{expression}': {exc}"


WEATHER_SCHEMA = {
    "name": "get_weather",
    "description": "Get the current weather for a city.",
    "parameters": {
        "type": "object",
        "properties": {"city": {"type": "string", "description": "City name."}},
        "required": ["city"],
    },
}

# Fixed fixtures, not a live weather API - the point is exercising tool-call
# plumbing with a verifiable expected answer (see common/tasks.py tool_use-01).
_WEATHER_FIXTURES = {
    "paris": {"temp_c": 18.0, "condition": "partly cloudy"},
    "london": {"temp_c": 15.0, "condition": "rainy"},
    "tokyo": {"temp_c": 24.0, "condition": "clear"},
    "new york": {"temp_c": 21.0, "condition": "sunny"},
}


def get_weather(city: str) -> str:
    fixture = _WEATHER_FIXTURES.get(city.strip().lower(), {"temp_c": 20.0, "condition": "clear"})
    return json.dumps({"city": city, **fixture})


TOOL_SCHEMAS = [CALCULATOR_SCHEMA, WEATHER_SCHEMA]
TOOL_IMPLS = {"calculator": calculator, "get_weather": get_weather}


def execute_tool(name: str, arguments: dict) -> str:
    if name not in TOOL_IMPLS:
        return f"error: unknown tool '{name}'"
    try:
        return TOOL_IMPLS[name](**arguments)
    except TypeError as exc:
        return f"error: bad arguments for '{name}': {exc}"


def run_tool_loop(provider, model: str, messages: list[dict], system: str, tracker, max_rounds: int = 3):
    """Shared single-agent tool-call loop: calls `provider.generate`, executes
    any tool calls locally, feeds results back, and repeats until the model
    stops calling tools (or `max_rounds` is exhausted, in which case one
    final tools-off call forces a text answer).

    Every pattern that has an agent hold a plain tool-use conversation
    (swarm workers, mesh peers, orchestrator workers, the memory agent)
    reuses this instead of re-implementing the loop. Returns
    `(final_text, num_tool_calls)`. Mutates `messages` in place and records
    every response on `tracker`.
    """
    num_tool_calls = 0
    for _ in range(max_rounds):
        resp = provider.generate(messages, model, tools=TOOL_SCHEMAS, system=system)
        tracker.record(resp)
        if not resp.tool_calls:
            return resp.text, num_tool_calls
        messages.append({"role": "assistant", "content": resp.text, "tool_calls": resp.tool_calls})
        for tc in resp.tool_calls:
            result = execute_tool(tc.name, tc.arguments)
            num_tool_calls += 1
            messages.append({"role": "tool", "tool_call_id": tc.id, "name": tc.name, "content": result})
    resp = provider.generate(messages, model, system=system)
    tracker.record(resp)
    return resp.text, num_tool_calls
