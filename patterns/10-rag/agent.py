"""RAG (retrieval-augmented generation): retrieval happens automatically,
before generation, from a pre-built corpus - not as an agent-decided tool
call, and not written by the agent itself.

Contrast with `05-agentic-memory` (the agent explicitly decides to call a
`recall` tool against a store it wrote to itself in an earlier session) and
`00-single-agent-baseline` (facts sit directly in the context window, no
retrieval step at all): here the corpus is built once up front from the
task's seed facts, the top-k relevant chunks are retrieved by keyword
overlap (`common/retrieval.py`) and stuffed into the system prompt before
the single `provider.generate` call - the agent never chooses whether to
retrieve, and never gets to skip a relevant fact because it forgot to call
a tool. This isolates classic retrieve-then-generate: does grounding in
pre-indexed context beat relying on in-context recall or an agent-driven
memory tool call?

Tasks with no seed facts (reasoning/tool_use/research/coordination) have an
empty corpus, so this pattern behaves like the baseline for them - retrieval
architecture only pays off when there's something to retrieve, and the KPI
comparison should show that.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from common.harness import PatternResult
from common.providers import Provider, UsageTracker
from common.retrieval import Document, retrieve
from common.tasks import BenchmarkTask
from common.tools import run_tool_loop

RAG_SYSTEM_TEMPLATE = (
    "You are an agent answering a task. {context_block}\nUse tools if they help. If no "
    "retrieved context is relevant, answer from your own knowledge."
)

TOP_K = 3


def run_task(task: BenchmarkTask, provider: Provider, model: str) -> PatternResult:
    tracker = UsageTracker()

    seed_facts = task.metadata.get("seed_facts", [])
    corpus = [Document(id=f"fact-{i}", text=fact) for i, fact in enumerate(seed_facts)]
    retrieved = retrieve(corpus, task.prompt, k=TOP_K) if corpus else []

    context_block = (
        "Relevant retrieved context:\n" + "\n".join(f"- {d.text}" for d in retrieved)
        if retrieved
        else "No retrieved context was found for this query."
    )
    system = RAG_SYSTEM_TEMPLATE.format(context_block=context_block)

    messages: list[dict] = [{"role": "user", "content": task.prompt}]
    final_answer, num_tool_calls = run_tool_loop(provider, model, messages, system, tracker)

    return PatternResult(
        final_answer=final_answer,
        tracker=tracker,
        num_tool_calls=num_tool_calls,
        num_agents_used=1,
        num_agent_messages=0,
        extra={"corpus_size": len(corpus), "num_retrieved": len(retrieved)},
    )
