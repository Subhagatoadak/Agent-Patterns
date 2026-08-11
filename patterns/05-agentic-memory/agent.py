"""Agentic memory: a persistent, disk-backed memory store plus a genuine
write (session 1) -> context reset -> recall (session 2) loop.

Contrast with `00-single-agent-baseline`, which only "remembers" seeded
facts because they're still sitting in the same context window. Here,
seeded facts are written to a persistent SQLite store by one conversation,
that conversation's context is then thrown away entirely, and a brand new
conversation must call the `recall` tool to retrieve anything relevant
before it can answer. The only way information survives the reset is
through the store - that's the actual mechanism this pattern is testing,
not a smarter model.

Reproducibility note: the store is namespaced by `(provider, model,
task_id)` and cleared at the start of every run, so repeated benchmark
runs don't accumulate memory across tasks or leak between providers. A
real deployment would use one persistent namespace per user/agent
instead - see README for why that tradeoff was made here.
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from common.harness import PatternResult
from common.providers import Provider, UsageTracker
from common.tasks import BenchmarkTask
from common.tools import TOOL_SCHEMAS, execute_tool

DB_PATH = Path(__file__).parent / "memory_store" / "store.db"

REMEMBER_SCHEMA = {
    "name": "remember",
    "description": "Store one fact in persistent memory so it can be recalled in a future session.",
    "parameters": {
        "type": "object",
        "properties": {"fact": {"type": "string"}},
        "required": ["fact"],
    },
}
RECALL_SCHEMA = {
    "name": "recall",
    "description": "Search persistent memory for facts relevant to a query.",
    "parameters": {
        "type": "object",
        "properties": {"query": {"type": "string"}},
        "required": ["query"],
    },
}
MEMORY_TOOLS = [REMEMBER_SCHEMA, RECALL_SCHEMA]

WRITE_SYSTEM = (
    "You are an agent with a persistent memory store. Store every fact you are given by calling "
    "the 'remember' tool once per individual fact. Once you've stored them all, reply with 'DONE'."
)
ANSWER_SYSTEM = (
    "You are an agent with a persistent memory store built up in earlier sessions, but you have "
    "NO memory of any specific facts in your current context. If the task might depend on "
    "something you were told before, call 'recall' with a relevant search query BEFORE answering. "
    "You also have calculator/get_weather tools available."
)
MAX_WRITE_TURNS_PER_FACT = 1
MAX_ANSWER_TURNS = 5


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS memories (namespace TEXT, content TEXT)")
    conn.commit()
    return conn


def _remember(conn: sqlite3.Connection, namespace: str, fact: str) -> str:
    conn.execute("INSERT INTO memories (namespace, content) VALUES (?, ?)", (namespace, fact))
    conn.commit()
    return "stored"


def _recall(conn: sqlite3.Connection, namespace: str, query: str, k: int = 5) -> str:
    rows = conn.execute("SELECT content FROM memories WHERE namespace = ?", (namespace,)).fetchall()
    query_words = set(query.lower().split())
    scored = []
    for (content,) in rows:
        overlap = len(query_words & set(content.lower().split()))
        if overlap > 0:
            scored.append((overlap, content))
    scored.sort(key=lambda pair: -pair[0])
    top = [content for _, content in scored[:k]]
    return "\n".join(top) if top else "(no relevant memories found)"


def run_task(task: BenchmarkTask, provider: Provider, model: str) -> PatternResult:
    tracker = UsageTracker()
    conn = _connect()
    namespace = f"{provider.name}:{model}:{task.id}"
    conn.execute("DELETE FROM memories WHERE namespace = ?", (namespace,))
    conn.commit()

    num_remember_calls = 0
    num_recall_calls = 0
    num_tool_calls = 0

    seed_facts = task.metadata.get("seed_facts")
    if seed_facts:
        write_messages = [{"role": "user", "content": "Please remember these facts: " + " ".join(seed_facts)}]
        for _ in range(len(seed_facts) + MAX_WRITE_TURNS_PER_FACT):
            resp = provider.generate(write_messages, model, tools=MEMORY_TOOLS, system=WRITE_SYSTEM)
            tracker.record(resp)
            if not resp.tool_calls:
                break
            write_messages.append({"role": "assistant", "content": resp.text, "tool_calls": resp.tool_calls})
            for tc in resp.tool_calls:
                result = _remember(conn, namespace, tc.arguments.get("fact", "")) if tc.name == "remember" else "error: unexpected tool in write session"
                num_remember_calls += 1 if tc.name == "remember" else 0
                num_tool_calls += 1
                write_messages.append({"role": "tool", "tool_call_id": tc.id, "name": tc.name, "content": result})

    answer_tools = MEMORY_TOOLS + TOOL_SCHEMAS
    messages: list[dict] = [{"role": "user", "content": task.prompt}]
    final_answer = ""
    for _ in range(MAX_ANSWER_TURNS):
        resp = provider.generate(messages, model, tools=answer_tools, system=ANSWER_SYSTEM)
        tracker.record(resp)

        if resp.tool_calls:
            messages.append({"role": "assistant", "content": resp.text, "tool_calls": resp.tool_calls})
            for tc in resp.tool_calls:
                if tc.name == "recall":
                    result = _recall(conn, namespace, tc.arguments.get("query", ""))
                    num_recall_calls += 1
                elif tc.name == "remember":
                    result = _remember(conn, namespace, tc.arguments.get("fact", ""))
                    num_remember_calls += 1
                else:
                    result = execute_tool(tc.name, tc.arguments)
                num_tool_calls += 1
                messages.append({"role": "tool", "tool_call_id": tc.id, "name": tc.name, "content": result})
            continue

        final_answer = resp.text
        break

    conn.close()
    return PatternResult(
        final_answer=final_answer,
        tracker=tracker,
        num_tool_calls=num_tool_calls,
        num_agents_used=1,
        num_agent_messages=0,
        extra={
            "had_seed_facts": bool(seed_facts),
            "num_remember_calls": num_remember_calls,
            "num_recall_calls": num_recall_calls,
        },
    )
