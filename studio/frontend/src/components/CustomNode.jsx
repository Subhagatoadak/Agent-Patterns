import React from "react";
import { Handle, Position } from "reactflow";

const STATUS_LABEL = {
  running: "RUNNING",
  done: "DONE",
  error: "ERROR",
};

export default function CustomNode({ data, selected }) {
  const status = data.status || "idle";

  return (
    <div
      className={`studio-node node-${status} ${selected ? "studio-node-selected" : ""}`}
      title={data.description}
    >
      {data.nodeType !== "input" && <Handle type="target" position={Position.Top} id="in" />}

      {data.category && <div className="studio-node-category">{data.category}</div>}

      <div className="studio-node-header">
        <span>{data.label}</span>
        {STATUS_LABEL[status] && <span className={`studio-node-status status-${status}`}>{STATUS_LABEL[status]}</span>}
      </div>

      <div className="studio-node-body">
        {data.subtitle && <div className="studio-node-subtitle">{data.subtitle}</div>}
        {data.output && (
          <div className="studio-node-output" title={data.output}>
            {data.output.length > 140 ? `${data.output.slice(0, 140)}…` : data.output}
          </div>
        )}
        {data.error && <div className="studio-node-error">{data.error}</div>}
      </div>

      {data.nodeType !== "output" && <Handle type="source" position={Position.Bottom} id="out" />}
    </div>
  );
}
