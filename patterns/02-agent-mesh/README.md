# 02 - Agent Mesh

**Pattern:** specialized peers connected by direct, agent-decided edges,
instead of a shared blackboard (`01-agent-swarm`) or a central dispatcher
(`06-orchestrator-worker`).

## Topology

```
Researcher <---> Drafter <---> Critic
 (tools,           (no tools,     (reviews,
  seeded facts)      no facts)      no tools)
```

- **Drafter** is the only peer that sees the original task. It has no
  tools and no seeded facts.
- **Researcher** owns the tools (`common/tools.py`) and, on memory tasks,
  is the only peer privately told the seeded facts.
- **Critic** reviews the Drafter's draft and either approves it or sends
  back concrete feedback (up to 2 revision rounds).

Peers talk to each other directly - the Drafter decides, per task, whether
to cross the Drafter<->Researcher edge at all (`ASK_RESEARCHER: <question>`)
before drafting, and whether to accept the Critic's verdict. Nothing is
scheduled by a central controller.

## What this is testing

Because the Drafter has neither tools nor seeded facts, `tool_use` and
`memory` tasks only succeed if the Drafter *recognizes* it needs to route
across the Researcher edge - that recognition step, not raw model
capability, is what the mesh pattern is actually adding over the baseline.
A model that drafts confidently without asking will score low on those
categories even though "the information was available somewhere in the
mesh." Compare `extra.used_researcher_edge` in the raw results against
`score` to see how often that failure mode happens per provider.

The `coordination-01-plan-review` task exercises the Drafter<->Critic
revision loop directly (it already asks for a self-critique-and-revise, so
having a dedicated Critic peer should be a natural fit).

## Run it

```bash
cd patterns/02-agent-mesh
python benchmark.py --providers anthropic openai gemini --repeats 3
python benchmark.py --dry-run
```
