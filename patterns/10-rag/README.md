# 10 - RAG (Retrieval-Augmented Generation)

**Pattern:** retrieval happens automatically, before generation, from a
corpus built up front - not as an agent-decided tool call, and not written
by the agent itself. `common/retrieval.py` retrieves the top-k relevant
chunks by keyword overlap and stuffs them into the system prompt before a
single `provider.generate` call.

## Why it's here

Contrast with `05-agentic-memory` (the agent explicitly *decides* to call a
`recall` tool against a store it wrote to itself in an earlier session) and
`00-single-agent-baseline` (seeded facts sit directly in the context
window - no retrieval step at all, "recall" is just in-context attention):
this pattern removes the agent's discretion entirely. It can't forget to
retrieve, and it can't choose not to - the top-k relevant documents are
always injected before it ever sees the task. This isolates classic
retrieve-then-generate as its own architecture: does grounding in
pre-indexed context beat relying on in-context recall or an agent-driven
memory tool call, and at what cost (no extra LLM call here at all - the
retrieval step is a local keyword lookup, not a model call)?

The corpus is built per-task from `task.metadata["seed_facts"]` (the same
facts `05-agentic-memory` and `00-single-agent-baseline` use for their
memory-category tasks), so all three patterns are tested against the exact
same information, differing only in *how* they get from "the fact exists
somewhere" to "the fact is in front of the model when it answers."

Tasks with no seed facts (`reasoning`/`tool_use`/`research`/`coordination`)
get an empty corpus, so this pattern behaves identically to the baseline on
them - retrieval only has something to pay off on tasks that actually have
a corpus, and the KPI comparison should make that visible rather than
hiding it.

## What to look at in results

- `extra.corpus_size` / `extra.num_retrieved` - whether there was anything
  to retrieve, and how much of it the keyword retriever actually surfaced.
- Compare `mean_score` on `memory-*` tasks against `05-agentic-memory` (pays
  for write + recall tool calls) and `00-single-agent-baseline` (pays
  nothing extra, but only "remembers" because the context window never
  resets) to see where retrieval sits on that spectrum.

## Run it

```bash
cd patterns/10-rag
python benchmark.py --providers anthropic openai gemini --repeats 3
python benchmark.py --dry-run   # structural self-test, no network calls/cost
```

Results land in `results/10-rag_<timestamp>.json`.
