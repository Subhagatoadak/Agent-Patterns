import React from "react";

const CATEGORY_LABELS = {
  io: "I/O",
  compute: "Compute",
  evaluate: "Evaluate",
  knowledge: "Knowledge",
  tool: "Tool",
  memory: "Memory",
};

export default function Palette({ nodeTypes, onLoadExample }) {
  const byCategory = {};
  for (const nt of nodeTypes) {
    byCategory[nt.category] = byCategory[nt.category] || [];
    byCategory[nt.category].push(nt);
  }

  const onDragStart = (event, nodeType) => {
    event.dataTransfer.setData("application/agent-patterns-node", JSON.stringify(nodeType));
    event.dataTransfer.effectAllowed = "move";
  };

  return (
    <div className="studio-palette">
      <h2>Blocks</h2>
      <p className="studio-hint">Drag a block onto the canvas.</p>

      {Object.entries(byCategory).map(([category, items]) => (
        <div key={category} className="studio-palette-group">
          <h3>{CATEGORY_LABELS[category] || category}</h3>
          {items.map((nt) => (
            <div
              key={nt.type}
              className="studio-palette-item"
              draggable
              onDragStart={(e) => onDragStart(e, nt)}
              title={nt.description}
            >
              {nt.label}
            </div>
          ))}
        </div>
      ))}

      <div className="studio-palette-group">
        <h3>Examples</h3>
        <button className="studio-example-btn" onClick={() => onLoadExample("reflection")}>
          Reflection
        </button>
        <button className="studio-example-btn" onClick={() => onLoadExample("debate")}>
          Debate / Ensemble
        </button>
        <button className="studio-example-btn" onClick={() => onLoadExample("rag")}>
          RAG
        </button>
      </div>
    </div>
  );
}
