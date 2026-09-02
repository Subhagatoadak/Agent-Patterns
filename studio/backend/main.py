"""FastAPI app for the Agent-Patterns visual studio: a drag-and-drop canvas
(studio/frontend, React + React Flow) wired to REAL execution of this
repo's common/ building blocks - not a simulated demo. See studio/README.md
for how to run both halves.

Local dev tool only - CORS is wide open and there's no auth, because this
is meant to run on localhost next to `npm run dev`, never deployed as-is.
"""

from __future__ import annotations

import sys
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(THIS_DIR))  # sibling modules: engine, node_types, schemas
sys.path.insert(0, str(THIS_DIR.parents[1]))  # repo root: common/

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from engine import run_graph
from node_types import NODE_CATALOG
from schemas import Graph

app = FastAPI(title="Agent-Patterns Studio")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/node-types")
def node_types() -> list[dict]:
    return NODE_CATALOG


@app.websocket("/ws/run")
async def ws_run(websocket: WebSocket) -> None:
    """Client sends one JSON message ({"graph": ..., "dry_run": bool}) to
    kick off a run, then receives a stream of {"type": "node_status", ...}
    events (one 'running' then one 'done'/'error' per node) followed by a
    final {"type": "run_complete", ...} summary."""
    await websocket.accept()
    try:
        payload = await websocket.receive_json()
        graph = Graph(**payload["graph"])
        dry_run = bool(payload.get("dry_run", False))
        await run_graph(graph, websocket.send_json, dry_run=dry_run)
    except WebSocketDisconnect:
        pass
    except Exception as exc:
        await websocket.send_json({"type": "run_error", "error": f"{type(exc).__name__}: {exc}"})
    finally:
        try:
            await websocket.close()
        except RuntimeError:
            pass  # already closed (e.g. client disconnected mid-run)


if __name__ == "__main__":
    import uvicorn

    # 0.0.0.0, not 127.0.0.1: inside a container, binding loopback-only
    # makes the service unreachable through Docker's published port even
    # though it's fine on bare metal. Harmless locally too - see the "local
    # dev tool only, no auth" note in studio/README.md.
    uvicorn.run(app, host="0.0.0.0", port=8420)
