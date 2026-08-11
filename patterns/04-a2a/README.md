# 04 - A2A (Agent2Agent Protocol)

**Pattern:** two genuinely separate agent processes talking over the real
[A2A protocol](https://a2a-protocol.org/) - agent card discovery followed
by JSON-RPC `message/send` over HTTP - instead of an in-process peer call
(`02-agent-mesh`) or a subprocess protocol built for tool access
(`03-mcp`). A2A is a protocol for agent-to-agent interoperability
specifically, which is what this pattern benchmarks: the round-trip cost
and reliability of two independently-deployed agents collaborating.

## Topology

```
Answerer (this process)  <--- A2A: agent-card fetch + message/send --->  Specialist (subprocess, own HTTP server)
   no tools, no facts                                                      owns tools + seeded facts
```

- **`specialist_server.py`** is a real A2A server (`a2a.server.apps.A2AStarletteApplication`
  + `AgentExecutor` + `uvicorn`), serving its Agent Card at
  `/.well-known/agent-card.json` and answering `message/send` requests by
  running the shared `common/tools.py` tool-use loop.
- **`agent.py`**'s `run_task` plays the Answerer: it has no tools and no
  seeded facts, and decides per-task whether to cross the wire to the
  Specialist (`ASK_SPECIALIST: <question>`), exactly like the mesh
  pattern's Drafter/Researcher dynamic routing - the difference here is
  the Specialist is a separate OS process reachable only over HTTP.
- Each `run_task` call spawns a **fresh** Specialist subprocess on a free
  local port and tears it down afterward (mirroring `03-mcp`'s per-task
  MCP server) - isolated, reproducible runs at the cost of subprocess
  startup latency.
- The Specialist's reply is a small JSON envelope (`{"answer":...,
  "usage":{...}}`), not just text - that's how token/latency/tool-call
  accounting crosses the process boundary back into this pattern's KPIs,
  since the only channel used is the A2A message content itself (no
  side-channel access into the subprocess).

## Dependency note

`a2a-sdk` is pinned to `0.3.0` in the root `requirements.txt`. Versions
`1.x` restructured the server module (no more
`a2a.server.apps.A2AStarletteApplication`) in a way that isn't documented
anywhere public yet as of when this was written - `0.3.0` is the last line
matching the officially documented `AgentExecutor` + `A2AStarletteApplication`
pattern this code uses. If you bump it, re-verify the symbols this code
imports still exist (`python -c "from a2a.server.apps import
A2AStarletteApplication"` etc.) before trusting the new version.

## What to expect

`num_agent_messages` counts real A2A protocol messages (request +
response), and `num_agents_used` is `2` whenever the Specialist edge gets
used - compare these, plus the extra subprocess-startup latency, against
`02-agent-mesh`'s equivalent numbers to see the concrete cost of the same
architecture crossing a real process/network boundary instead of staying
in-process.

## Run it

```bash
cd patterns/04-a2a
python benchmark.py --providers anthropic openai gemini --repeats 3
python benchmark.py --dry-run   # subprocess + real A2A HTTP round-trip;
                                 # only the LLM calls (both agents) are faked
```

You can also run the Specialist standalone for debugging:
`A2A_PROVIDER=anthropic A2A_MODEL=claude-sonnet-4-5 A2A_PORT=9999 python specialist_server.py`,
then check `curl http://127.0.0.1:9999/.well-known/agent-card.json`.
