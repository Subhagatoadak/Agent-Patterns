const BACKEND_HTTP = "http://127.0.0.1:8420";
const BACKEND_WS = "ws://127.0.0.1:8420";

export async function fetchNodeTypes() {
  const res = await fetch(`${BACKEND_HTTP}/api/node-types`);
  if (!res.ok) throw new Error(`GET /api/node-types failed: ${res.status}`);
  return res.json();
}

/**
 * Opens the run WebSocket, sends {graph, dry_run}, and invokes onEvent for
 * every event the backend streams back (node_status* then run_complete /
 * run_error). Returns the WebSocket so the caller can close it early.
 */
export function runGraph(graph, dryRun, onEvent, onClose) {
  const ws = new WebSocket(`${BACKEND_WS}/ws/run`);

  ws.onopen = () => {
    ws.send(JSON.stringify({ graph, dry_run: dryRun }));
  };
  ws.onmessage = (msg) => {
    onEvent(JSON.parse(msg.data));
  };
  ws.onerror = () => {
    onEvent({ type: "run_error", error: "WebSocket connection failed - is studio/backend running on :8420?" });
  };
  ws.onclose = () => {
    if (onClose) onClose();
  };

  return ws;
}
