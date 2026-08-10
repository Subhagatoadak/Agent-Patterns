# 03 - MCP (Model Context Protocol)

**Pattern:** one agent, but its tools live behind a real MCP server, not in
the agent's own process. This benchmarks tool *decoupling* via a standard
protocol rather than a smarter agent architecture.

## How it works

- `server.py` is a real [MCP](https://modelcontextprotocol.io) server
  (built with `mcp.server.fastmcp.FastMCP`) exposing `calculator` and
  `get_weather` - the same underlying implementations as
  `common/tools.py`, just served over the protocol instead of imported.
- `agent.py` never imports those tool functions. It spawns `server.py` as
  a subprocess over MCP's stdio transport, calls `list_tools()` to
  discover what's available at run time, converts the returned JSON
  schemas into this repo's provider-agnostic tool format, and calls
  `call_tool()` for every tool invocation the model makes.
- Everything else (the ReAct-style loop, message threading) is identical
  to the single-agent baseline - the only difference is where the tools
  live and how they're invoked.

## Dependency note

`mcp` is pinned to `1.29.0` in the root `requirements.txt`, not left
floating. `mcp` 2.0.0 shipped a materially different server API
(`mcp.server.mcpserver` instead of the classic
`mcp.server.fastmcp.FastMCP` used here); bump the pin deliberately and
update `server.py`/`agent.py` together if you do.

## What to expect

`num_agent_messages` here counts MCP `call_tool` round-trips - the
cross-process protocol cost this pattern pays that the baseline (in-process
function call) does not. On these toy tools that cost is small, but it's
the same mechanism that matters when the "tool" is actually a remote
service, a different language runtime, or a third-party MCP server you
don't control - decoupling has a fixed protocol tax that's worth measuring
even when the tools themselves are trivial.

## Run it

```bash
cd patterns/03-mcp
python benchmark.py --providers anthropic openai gemini --repeats 3
python benchmark.py --dry-run   # the LLM call is faked, but the MCP server
                                 # subprocess and protocol round-trip are real
```

You can also run the server standalone for debugging: `python server.py`
(it will sit waiting for a client on stdio - that's expected, not a hang).
