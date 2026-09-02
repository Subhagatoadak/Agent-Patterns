import React, { useCallback, useEffect, useRef, useState } from "react";
import ReactFlow, {
  Background,
  Controls,
  MarkerType,
  MiniMap,
  ReactFlowProvider,
  addEdge,
  useEdgesState,
  useNodesState,
  useReactFlow,
} from "reactflow";

import Palette from "./components/Palette.jsx";
import NodeConfigPanel from "./components/NodeConfigPanel.jsx";
import RunPanel from "./components/RunPanel.jsx";
import CustomNode from "./components/CustomNode.jsx";
import { fetchNodeTypes, runGraph } from "./api.js";

import reflectionExample from "./examples/reflection.json";
import debateExample from "./examples/debate.json";
import ragExample from "./examples/rag.json";

const EXAMPLES = { reflection: reflectionExample, debate: debateExample, rag: ragExample };
const NODE_RENDERERS = { block: CustomNode };
let idCounter = 0;
const nextId = (prefix) => `${prefix}-${Date.now()}-${idCounter++}`;

function subtitleFor(nodeType, fieldData) {
  if (["agent", "critic", "judge"].includes(nodeType)) {
    return [fieldData.provider, fieldData.model].filter(Boolean).join(" / ") || fieldData.provider;
  }
  if (nodeType === "tool") return fieldData.tool_name;
  return undefined;
}

function StudioApp() {
  const [nodeTypes, setNodeTypes] = useState([]);
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [selectedNodeId, setSelectedNodeId] = useState(null);
  const [running, setRunning] = useState(false);
  const [dryRun, setDryRun] = useState(true);
  const [log, setLog] = useState([]);
  const [summary, setSummary] = useState(null);
  const [loadError, setLoadError] = useState(null);
  const [flash, setFlash] = useState(0);

  const reactFlowWrapper = useRef(null);
  const wsRef = useRef(null);
  const { project } = useReactFlow();

  useEffect(() => {
    fetchNodeTypes()
      .then(setNodeTypes)
      .catch((err) => setLoadError(`Could not reach studio backend: ${err.message}. Is 'python studio/backend/main.py' running on :8420?`));
  }, []);

  const nodeTypeDef = (nodeType) => nodeTypes.find((nt) => nt.type === nodeType);

  const makeNode = useCallback(
    (nodeType, position, fieldData) => {
      const def = nodeTypeDef(nodeType);
      const resolvedFieldData = { ...fieldData };
      if (def) {
        for (const f of def.fields) {
          if (!(f.name in resolvedFieldData)) resolvedFieldData[f.name] = f.default;
        }
      }
      return {
        id: nextId(nodeType),
        type: "block",
        position,
        data: {
          nodeType,
          label: def?.label || nodeType,
          category: def?.category || "compute",
          description: def?.description || "",
          status: "idle",
          subtitle: subtitleFor(nodeType, resolvedFieldData),
          ...resolvedFieldData,
        },
      };
    },
    [nodeTypes]
  );

  const onConnect = useCallback((params) => setEdges((eds) => addEdge({ ...params, id: nextId("edge") }, eds)), [setEdges]);

  const onDragOver = useCallback((event) => {
    event.preventDefault();
    event.dataTransfer.dropEffect = "move";
  }, []);

  const onDrop = useCallback(
    (event) => {
      event.preventDefault();
      const raw = event.dataTransfer.getData("application/agent-patterns-node");
      if (!raw) return;
      const nt = JSON.parse(raw);
      const bounds = reactFlowWrapper.current.getBoundingClientRect();
      const position = project({ x: event.clientX - bounds.left, y: event.clientY - bounds.top });
      setNodes((nds) => nds.concat(makeNode(nt.type, position, {})));
    },
    [project, setNodes, makeNode]
  );

  const onNodeClick = useCallback((_, node) => setSelectedNodeId(node.id), []);
  const onPaneClick = useCallback(() => setSelectedNodeId(null), []);

  const onFieldChange = useCallback(
    (nodeId, newFieldData) => {
      setNodes((nds) =>
        nds.map((n) => {
          if (n.id !== nodeId) return n;
          const { nodeType, label, category, description, status, output, error } = n.data;
          return {
            ...n,
            data: {
              nodeType,
              label,
              category,
              description,
              status,
              output,
              error,
              subtitle: subtitleFor(nodeType, newFieldData),
              ...newFieldData,
            },
          };
        })
      );
    },
    [setNodes]
  );

  const onDeleteNode = useCallback(
    (nodeId) => {
      setNodes((nds) => nds.filter((n) => n.id !== nodeId));
      setEdges((eds) => eds.filter((e) => e.source !== nodeId && e.target !== nodeId));
      setSelectedNodeId(null);
    },
    [setNodes, setEdges]
  );

  const loadExample = useCallback(
    (name) => {
      const example = EXAMPLES[name];
      if (!example) return;
      const builtNodes = example.nodes.map((n) => {
        const built = makeNode(n.type, n.position, n.fieldData);
        built.id = n.id; // keep example's stable ids so its edges resolve
        return built;
      });
      setNodes(builtNodes);
      setEdges(
        example.edges.map((e) => ({
          ...e,
          type: "step",
          markerEnd: { type: MarkerType.ArrowClosed, color: "#000", width: 18, height: 18 },
        }))
      );
      setSelectedNodeId(null);
      setSummary(null);
      setLog([]);
    },
    [makeNode, setNodes, setEdges]
  );

  const extractFieldData = (node) => {
    const def = nodeTypeDef(node.data.nodeType);
    const out = {};
    if (def) {
      for (const f of def.fields) out[f.name] = node.data[f.name] ?? f.default;
    }
    return out;
  };

  const setNodeStatus = (nodeId, patch) => {
    setNodes((nds) => nds.map((n) => (n.id === nodeId ? { ...n, data: { ...n.data, ...patch } } : n)));
  };

  // Edges feeding INTO a running node go red/animated - a visible "data is
  // moving through here right now" pulse - then freeze back to black once
  // that node finishes.
  const setIncomingEdgesAnimated = (nodeId, animated) => {
    setEdges((eds) =>
      eds.map((e) => (e.target === nodeId ? { ...e, animated, style: animated ? { stroke: "#ff1e1e" } : undefined } : e))
    );
  };

  const onRun = useCallback(() => {
    if (!nodes.some((n) => n.data.nodeType === "input")) {
      setLog([{ level: "error", text: "Add a Task Input block first." }]);
      return;
    }
    setNodes((nds) => nds.map((n) => ({ ...n, data: { ...n.data, status: "idle", output: undefined, error: undefined } })));
    setEdges((eds) => eds.map((e) => ({ ...e, animated: false, style: undefined })));
    setSummary(null);
    setLog([{ level: "info", text: dryRun ? "Starting dry run (no API calls)…" : "Starting run…" }]);
    setRunning(true);
    setFlash((f) => f + 1);

    const graph = {
      nodes: nodes.map((n) => ({ id: n.id, type: n.data.nodeType, data: extractFieldData(n) })),
      edges: edges.map((e) => ({ id: e.id, source: e.source, target: e.target })),
    };

    wsRef.current = runGraph(
      graph,
      dryRun,
      (event) => {
        if (event.type === "node_status") {
          setNodeStatus(event.node_id, { status: event.status, output: event.output, error: event.error });
          setIncomingEdgesAnimated(event.node_id, event.status === "running");
          setLog((l) => l.concat([{ level: event.status === "error" ? "error" : "info", text: `${event.node_id}: ${event.status}${event.error ? " - " + event.error : ""}` }]));
        } else if (event.type === "run_complete") {
          setSummary(event);
          setLog((l) => l.concat([{ level: "success", text: "Run complete." }]));
          setRunning(false);
        } else if (event.type === "run_error") {
          setLog((l) => l.concat([{ level: "error", text: `Run error: ${event.error}` }]));
          setRunning(false);
        }
      },
      () => setRunning(false)
    );
  }, [nodes, edges, dryRun, setNodes]);

  const onStop = useCallback(() => {
    if (wsRef.current) wsRef.current.close();
    setRunning(false);
    setLog((l) => l.concat([{ level: "info", text: "Stopped." }]));
  }, []);

  const selectedNode = nodes.find((n) => n.id === selectedNodeId) || null;

  return (
    <div className="studio-layout">
      {running && <div className="studio-flash" key={flash} />}
      <header className="studio-header">
        <h1>Agent-Patterns Studio</h1>
        <span className="studio-hint">Drag. Wire. Run.</span>
      </header>

      {loadError && <div className="studio-banner-error">{loadError}</div>}

      <div className="studio-main">
        <Palette nodeTypes={nodeTypes} onLoadExample={loadExample} />

        <div className="studio-canvas" ref={reactFlowWrapper}>
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onConnect={onConnect}
            onDrop={onDrop}
            onDragOver={onDragOver}
            onNodeClick={onNodeClick}
            onPaneClick={onPaneClick}
            nodeTypes={NODE_RENDERERS}
            defaultEdgeOptions={{ type: "step", markerEnd: { type: MarkerType.ArrowClosed, color: "#000", width: 18, height: 18 } }}
            fitView
          >
            <Background />
            <Controls />
            <MiniMap pannable zoomable />
          </ReactFlow>
        </div>

        <div className="studio-sidebar-right">
          <NodeConfigPanel
            node={selectedNode}
            nodeTypeDef={selectedNode ? nodeTypeDef(selectedNode.data.nodeType) : null}
            onChange={onFieldChange}
            onDelete={onDeleteNode}
          />
          <RunPanel running={running} dryRun={dryRun} setDryRun={setDryRun} onRun={onRun} onStop={onStop} log={log} summary={summary} />
        </div>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <ReactFlowProvider>
      <StudioApp />
    </ReactFlowProvider>
  );
}
