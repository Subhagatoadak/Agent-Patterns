"""Graph executor: runs a studio graph (nodes + edges from the React Flow
canvas) against real `common/` code, one node at a time in topological
order, streaming a status event per node as it starts/finishes.

This is not a simulation - `dry_run=False` (the default) makes real
`provider.generate` calls exactly like any `patterns/*/agent.py`, costs
real tokens, and needs real API keys. `dry_run=True` swaps in
`common.harness.DryRunProvider` for every node, same structural-self-test
contract every `benchmark.py --dry-run` already uses, so the whole graph
can be exercised with zero network calls and zero cost.

Every node type here is a thin wrapper around something that already lives
in `common/` - `run_tool_loop`, `critique`, `judge_select`, `retrieve`,
`execute_tool` - the studio adds no new agent logic of its own, only a
canvas and an executor for wiring those pieces together visually.
"""

from __future__ import annotations

import asyncio
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Awaitable, Callable

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from common.critique import critique, judge_select
from common.evaluators import llm_judge_eval, rubric_eval
from common.harness import DryRunProvider
from common.providers import Provider, UsageTracker, default_model_for
from common.providers import get_provider as get_real_provider
from common.retrieval import Document, retrieve
from common.tools import execute_tool, run_tool_loop

from schemas import Graph, GraphNode

Emit = Callable[[dict[str, Any]], Awaitable[None]]


# --------------------------------------------------------------------------
# Topological sort
# --------------------------------------------------------------------------


def _topo_sort(nodes: list[GraphNode], edges: list) -> list[GraphNode]:
    node_by_id = {n.id: n for n in nodes}
    indegree = {n.id: 0 for n in nodes}
    adjacency: dict[str, list[str]] = {n.id: [] for n in nodes}

    for e in edges:
        if e.source not in node_by_id or e.target not in node_by_id:
            raise ValueError(f"edge references unknown node: {e.source} -> {e.target}")
        adjacency[e.source].append(e.target)
        indegree[e.target] += 1

    queue = sorted(nid for nid, d in indegree.items() if d == 0)
    order: list[str] = []
    while queue:
        nid = queue.pop(0)
        order.append(nid)
        for nxt in sorted(adjacency[nid]):
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)
        queue.sort()

    if len(order) != len(nodes):
        raise ValueError("graph has a cycle - the studio only executes DAGs")

    return [node_by_id[nid] for nid in order]


# --------------------------------------------------------------------------
# Execution context shared across every node in one run
# --------------------------------------------------------------------------


@dataclass
class ExecContext:
    tracker: UsageTracker
    original_prompt: str
    dry_run: bool
    memory: list[Document] = field(default_factory=list)
    _provider_cache: dict[str, Provider] = field(default_factory=dict)

    def get_provider(self, name: str) -> Provider:
        if name not in self._provider_cache:
            self._provider_cache[name] = DryRunProvider(name) if self.dry_run else get_real_provider(name)
        return self._provider_cache[name]

    def resolve_model(self, provider_name: str, model_field: str) -> str:
        return model_field or default_model_for(provider_name)


# --------------------------------------------------------------------------
# Per-node-type handlers - each one wraps exactly one common/ call
# --------------------------------------------------------------------------


async def _handle_input(ctx: ExecContext, node: GraphNode, inputs: list[str]) -> str:
    return node.data.get("prompt") or ctx.original_prompt


async def _handle_agent(ctx: ExecContext, node: GraphNode, inputs: list[str]) -> str:
    provider_name = node.data.get("provider", "anthropic")
    provider = ctx.get_provider(provider_name)
    model = ctx.resolve_model(provider_name, node.data.get("model", ""))
    system = node.data.get("system_prompt") or "You are a helpful agent."
    content = "\n\n".join(i for i in inputs if i) or ctx.original_prompt
    messages: list[dict] = [{"role": "user", "content": content}]

    if node.data.get("use_tools", True):
        text, _ = await asyncio.to_thread(run_tool_loop, provider, model, messages, system, ctx.tracker)
    else:
        resp = await asyncio.to_thread(provider.generate, messages, model, system=system)
        ctx.tracker.record(resp)
        text = resp.text
    return text


async def _handle_aggregator(ctx: ExecContext, node: GraphNode, inputs: list[str]) -> str:
    provider_name = node.data.get("provider", "anthropic")
    provider = ctx.get_provider(provider_name)
    model = ctx.resolve_model(provider_name, node.data.get("model", ""))
    instructions = node.data.get("instructions") or "Synthesize the inputs below into one final, concise answer."
    candidates = [i for i in inputs if i]
    if not candidates:
        return "(no inputs to synthesize)"

    listing = "\n\n".join(f"Input {i + 1}:\n{c}" for i, c in enumerate(candidates))
    prompt = f"Original task: {ctx.original_prompt}\n\n{instructions}\n\n{listing}"
    system = "You are an aggregator synthesizing multiple inputs into one coherent final answer."
    resp = await asyncio.to_thread(provider.generate, [{"role": "user", "content": prompt}], model, system=system)
    ctx.tracker.record(resp)
    return resp.text


async def _handle_eval_llm_judge(ctx: ExecContext, node: GraphNode, inputs: list[str]) -> str:
    provider_name = node.data.get("provider", "anthropic")
    provider = ctx.get_provider(provider_name)
    model = ctx.resolve_model(provider_name, node.data.get("model", ""))
    answer = inputs[0] if inputs else ""

    result = await asyncio.to_thread(
        llm_judge_eval, provider, model, ctx.tracker, task_prompt=ctx.original_prompt, answer=answer
    )
    return f"SCORE: {result.score:.2f}\n{result.rationale}"


async def _handle_eval_rubric(ctx: ExecContext, node: GraphNode, inputs: list[str]) -> str:
    provider_name = node.data.get("provider", "anthropic")
    provider = ctx.get_provider(provider_name)
    model = ctx.resolve_model(provider_name, node.data.get("model", ""))
    answer = inputs[0] if inputs else ""
    criteria = [c.strip() for c in (node.data.get("criteria") or "").splitlines() if c.strip()]
    if not criteria:
        return "(no criteria configured)"

    result = await asyncio.to_thread(
        rubric_eval, provider, model, ctx.tracker, task_prompt=ctx.original_prompt, answer=answer, criteria=criteria
    )
    passes = ", ".join(f"{'PASS' if v else 'FAIL'}: {c}" for c, v in result.criteria_results.items())
    return f"SCORE: {result.score:.2f} ({result.rationale})\n{passes}"


async def _handle_template(ctx: ExecContext, node: GraphNode, inputs: list[str]) -> str:
    template = node.data.get("template") or "{0}"
    try:
        return template.format(*inputs)
    except (IndexError, KeyError) as exc:
        return f"error: template references a missing input - {exc}"


async def _handle_critic(ctx: ExecContext, node: GraphNode, inputs: list[str]) -> str:
    provider_name = node.data.get("provider", "anthropic")
    provider = ctx.get_provider(provider_name)
    model = ctx.resolve_model(provider_name, node.data.get("model", ""))
    candidate = inputs[0] if inputs else ""

    result = await asyncio.to_thread(
        critique, provider, model, ctx.tracker, task_prompt=ctx.original_prompt, candidate_answer=candidate
    )
    return "APPROVED" if result.approved else f"REVISE: {result.feedback}"


async def _handle_judge(ctx: ExecContext, node: GraphNode, inputs: list[str]) -> str:
    provider_name = node.data.get("provider", "anthropic")
    provider = ctx.get_provider(provider_name)
    model = ctx.resolve_model(provider_name, node.data.get("model", ""))
    candidates = [i for i in inputs if i]
    if not candidates:
        return "(no candidates provided to judge)"

    verdict = await asyncio.to_thread(
        judge_select, provider, model, ctx.tracker, task_prompt=ctx.original_prompt, candidates=candidates
    )
    return candidates[verdict.winner_index]


async def _handle_retriever(ctx: ExecContext, node: GraphNode, inputs: list[str]) -> str:
    corpus_text = node.data.get("corpus", "") or ""
    docs = [Document(id=f"doc-{i}", text=line.strip()) for i, line in enumerate(corpus_text.splitlines()) if line.strip()]
    query = (inputs[0] if inputs and inputs[0] else ctx.original_prompt)
    top_k = int(node.data.get("top_k") or 3)

    results = retrieve(docs, query, k=top_k)
    return "\n".join(f"- {d.text}" for d in results) if results else "(no relevant context retrieved)"


async def _handle_tool(ctx: ExecContext, node: GraphNode, inputs: list[str]) -> str:
    tool_name = node.data.get("tool_name", "calculator")
    raw = (node.data.get("static_input") or "").strip() or (inputs[0] if inputs else "")
    args = {"expression": raw} if tool_name == "calculator" else {"city": raw}
    return execute_tool(tool_name, args)


async def _handle_memory_write(ctx: ExecContext, node: GraphNode, inputs: list[str]) -> str:
    fact = inputs[0] if inputs else ""
    if not fact:
        return "(nothing to store)"
    ctx.memory.append(Document(id=f"mem-{len(ctx.memory)}", text=fact))
    return f"stored: {fact}"


async def _handle_memory_recall(ctx: ExecContext, node: GraphNode, inputs: list[str]) -> str:
    query = node.data.get("query") or (inputs[0] if inputs else "") or ctx.original_prompt
    results = retrieve(ctx.memory, query, k=5)
    return "\n".join(f"- {d.text}" for d in results) if results else "(no relevant memories found)"


async def _handle_output(ctx: ExecContext, node: GraphNode, inputs: list[str]) -> str:
    return "\n\n".join(i for i in inputs if i)


NodeHandler = Callable[[ExecContext, GraphNode, list[str]], Awaitable[str]]

NODE_HANDLERS: dict[str, NodeHandler] = {
    "input": _handle_input,
    "agent": _handle_agent,
    "aggregator": _handle_aggregator,
    "critic": _handle_critic,
    "judge": _handle_judge,
    "eval_llm_judge": _handle_eval_llm_judge,
    "eval_rubric": _handle_eval_rubric,
    "template": _handle_template,
    "retriever": _handle_retriever,
    "tool": _handle_tool,
    "memory_write": _handle_memory_write,
    "memory_recall": _handle_memory_recall,
    "output": _handle_output,
}


# --------------------------------------------------------------------------
# Run a whole graph, emitting one event per node as it starts/finishes
# --------------------------------------------------------------------------


async def run_graph(graph: Graph, emit: Emit, *, dry_run: bool = False) -> dict:
    nodes = graph.nodes
    edges = graph.edges

    input_nodes = [n for n in nodes if n.type == "input"]
    if not input_nodes:
        raise ValueError("graph needs at least one Task Input node")

    order = _topo_sort(nodes, edges)

    incoming: dict[str, list[str]] = {n.id: [] for n in nodes}
    for e in edges:
        incoming[e.target].append(e.source)

    original_prompt = input_nodes[0].data.get("prompt", "")
    ctx = ExecContext(tracker=UsageTracker(), original_prompt=original_prompt, dry_run=dry_run)

    outputs: dict[str, str] = {}
    run_start = time.monotonic()

    for node in order:
        handler = NODE_HANDLERS.get(node.type)
        if handler is None:
            await emit({"type": "node_status", "node_id": node.id, "status": "error", "error": f"unknown node type '{node.type}'"})
            outputs[node.id] = ""
            continue

        await emit({"type": "node_status", "node_id": node.id, "status": "running"})
        node_start = time.monotonic()
        try:
            node_inputs = [outputs.get(src, "") for src in incoming[node.id]]
            result = await handler(ctx, node, node_inputs)
            outputs[node.id] = result
            await emit(
                {
                    "type": "node_status",
                    "node_id": node.id,
                    "status": "done",
                    "output": result,
                    "latency_s": round(time.monotonic() - node_start, 3),
                }
            )
        except Exception as exc:  # a bad node shouldn't abort the whole graph run
            outputs[node.id] = ""
            await emit(
                {
                    "type": "node_status",
                    "node_id": node.id,
                    "status": "error",
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )

    output_nodes = [n for n in nodes if n.type == "output"]
    final_answer = outputs.get(output_nodes[0].id, "") if output_nodes else ""

    summary = {
        "type": "run_complete",
        "final_answer": final_answer,
        "total_latency_s": round(time.monotonic() - run_start, 3),
        "num_llm_calls": ctx.tracker.num_llm_calls,
        "total_tokens": ctx.tracker.total_tokens,
        "dry_run": dry_run,
    }
    await emit(summary)
    return summary
