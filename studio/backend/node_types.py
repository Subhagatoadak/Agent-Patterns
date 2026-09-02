"""Node type catalog for the visual studio: what block types can be dragged
onto the canvas, and what each one's configurable fields are.

Single source of truth for both the frontend (fetched over `GET
/api/node-types` to render the palette and per-node config forms) and the
backend executor's dispatch table (`engine.NODE_HANDLERS`, keyed by the
same `type` string). Every entry here maps directly onto a function already
in `common/` - the studio doesn't invent any new execution logic, it just
gives the existing reusable components a canvas.
"""

from __future__ import annotations

PROVIDER_OPTIONS = ["anthropic", "openai", "gemini", "ollama"]

NODE_CATALOG = [
    {
        "type": "input",
        "label": "Task Input",
        "category": "io",
        "description": "The task prompt that starts the run. Exactly one per graph.",
        "fields": [
            {"name": "prompt", "type": "textarea", "label": "Task prompt", "default": ""},
        ],
    },
    {
        "type": "agent",
        "label": "Agent",
        "category": "compute",
        "description": "One LLM call, optionally with tools - common/tools.py run_tool_loop.",
        "fields": [
            {"name": "provider", "type": "select", "label": "Provider", "options": PROVIDER_OPTIONS, "default": "anthropic"},
            {"name": "model", "type": "text", "label": "Model (blank = provider default)", "default": ""},
            {
                "name": "system_prompt",
                "type": "textarea",
                "label": "System prompt",
                "default": "You are a helpful agent. Use tools if they help.",
            },
            {"name": "use_tools", "type": "boolean", "label": "Allow tool calls (calculator / get_weather)", "default": True},
        ],
    },
    {
        "type": "aggregator",
        "label": "Aggregator",
        "category": "compute",
        "description": "Synthesizes multiple upstream answers into one NEW answer (unlike Judge, which picks one candidate verbatim) - same role as the aggregator step in patterns/01-agent-swarm and patterns/06-orchestrator-worker.",
        "fields": [
            {"name": "provider", "type": "select", "label": "Provider", "options": PROVIDER_OPTIONS, "default": "anthropic"},
            {"name": "model", "type": "text", "label": "Model (blank = provider default)", "default": ""},
            {
                "name": "instructions",
                "type": "textarea",
                "label": "Synthesis instructions",
                "default": "Synthesize the inputs below into one final, concise answer to the original task.",
            },
        ],
    },
    {
        "type": "critic",
        "label": "Critic",
        "category": "evaluate",
        "description": "Reviews one candidate answer and approves or asks for revision - common/critique.py critique.",
        "fields": [
            {"name": "provider", "type": "select", "label": "Provider", "options": PROVIDER_OPTIONS, "default": "anthropic"},
            {"name": "model", "type": "text", "label": "Model (blank = provider default)", "default": ""},
        ],
    },
    {
        "type": "judge",
        "label": "Judge",
        "category": "evaluate",
        "description": "Picks the best of several candidate answers - common/critique.py judge_select.",
        "fields": [
            {"name": "provider", "type": "select", "label": "Provider", "options": PROVIDER_OPTIONS, "default": "anthropic"},
            {"name": "model", "type": "text", "label": "Model (blank = provider default)", "default": ""},
        ],
    },
    {
        "type": "eval_llm_judge",
        "label": "Eval: LLM Judge",
        "category": "evaluate",
        "description": "Grades the upstream answer 0-10 with a rationale - common/evaluators.py llm_judge_eval.",
        "fields": [
            {"name": "provider", "type": "select", "label": "Provider", "options": PROVIDER_OPTIONS, "default": "anthropic"},
            {"name": "model", "type": "text", "label": "Model (blank = provider default)", "default": ""},
        ],
    },
    {
        "type": "eval_rubric",
        "label": "Eval: Rubric",
        "category": "evaluate",
        "description": "Grades the upstream answer against an explicit checklist - common/evaluators.py rubric_eval.",
        "fields": [
            {"name": "provider", "type": "select", "label": "Provider", "options": PROVIDER_OPTIONS, "default": "anthropic"},
            {"name": "model", "type": "text", "label": "Model (blank = provider default)", "default": ""},
            {
                "name": "criteria",
                "type": "textarea",
                "label": "Criteria (one per line)",
                "default": "The answer is correct.\nThe answer is concise.",
            },
        ],
    },
    {
        "type": "template",
        "label": "Template",
        "category": "tool",
        "description": "Joins upstream inputs with a template string ({0}, {1}, ... placeholders) - no LLM, pure text formatting.",
        "fields": [
            {"name": "template", "type": "textarea", "label": "Template ({0}, {1}, ... = upstream inputs in edge order)", "default": "{0}"},
        ],
    },
    {
        "type": "retriever",
        "label": "Retriever",
        "category": "knowledge",
        "description": "Keyword-retrieves the top-k relevant lines from a corpus - common/retrieval.py retrieve.",
        "fields": [
            {"name": "corpus", "type": "textarea", "label": "Corpus (one fact per line)", "default": ""},
            {"name": "top_k", "type": "number", "label": "Top K", "default": 3},
        ],
    },
    {
        "type": "tool",
        "label": "Tool Call",
        "category": "tool",
        "description": "Direct call into common/tools.py - no LLM involved.",
        "fields": [
            {"name": "tool_name", "type": "select", "label": "Tool", "options": ["calculator", "get_weather"], "default": "calculator"},
            {"name": "static_input", "type": "text", "label": "Static input (blank = use upstream node's output)", "default": ""},
        ],
    },
    {
        "type": "memory_write",
        "label": "Memory Write",
        "category": "memory",
        "description": "Writes the upstream node's text into this run's in-memory store.",
        "fields": [],
    },
    {
        "type": "memory_recall",
        "label": "Memory Recall",
        "category": "memory",
        "description": "Recalls facts from this run's memory store relevant to a query - common/retrieval.py retrieve.",
        "fields": [
            {"name": "query", "type": "text", "label": "Query (blank = use task input)", "default": ""},
        ],
    },
    {
        "type": "output",
        "label": "Output",
        "category": "io",
        "description": "Marks the run's final answer. At least one per graph.",
        "fields": [],
    },
]

NODE_TYPES_BY_NAME = {n["type"]: n for n in NODE_CATALOG}
