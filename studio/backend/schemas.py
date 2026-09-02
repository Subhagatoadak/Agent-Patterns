"""Request/response shapes for the studio API - kept intentionally tiny:
a graph is just nodes + edges, matching what React Flow hands the frontend
natively, so no translation layer is needed between canvas state and the
wire format the backend executes.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class GraphNode(BaseModel):
    id: str
    type: str
    data: dict[str, Any] = Field(default_factory=dict)


class GraphEdge(BaseModel):
    id: str
    source: str
    target: str


class Graph(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]


class RunRequest(BaseModel):
    graph: Graph
    dry_run: bool = False
