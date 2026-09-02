import React from "react";

export default function NodeConfigPanel({ node, nodeTypeDef, onChange, onDelete }) {
  if (!node) {
    return (
      <div className="studio-config-panel">
        <h2>Config</h2>
        <p className="studio-hint">Select a node to edit its settings.</p>
      </div>
    );
  }

  const fields = nodeTypeDef ? nodeTypeDef.fields : [];

  const setField = (name, value) => {
    onChange(node.id, { ...node.data, [name]: value });
  };

  return (
    <div className="studio-config-panel">
      <h2>{node.data.label}</h2>
      <p className="studio-hint">{nodeTypeDef?.description}</p>

      {fields.length === 0 && <p className="studio-hint">This block has no settings - it just passes data through.</p>}

      {fields.map((field) => (
        <div key={field.name} className="studio-field">
          <label>{field.label}</label>
          {field.type === "textarea" && (
            <textarea
              rows={4}
              value={node.data[field.name] ?? field.default}
              onChange={(e) => setField(field.name, e.target.value)}
            />
          )}
          {field.type === "text" && (
            <input
              type="text"
              value={node.data[field.name] ?? field.default}
              onChange={(e) => setField(field.name, e.target.value)}
            />
          )}
          {field.type === "number" && (
            <input
              type="number"
              value={node.data[field.name] ?? field.default}
              onChange={(e) => setField(field.name, Number(e.target.value))}
            />
          )}
          {field.type === "boolean" && (
            <input
              type="checkbox"
              checked={node.data[field.name] ?? field.default}
              onChange={(e) => setField(field.name, e.target.checked)}
            />
          )}
          {field.type === "select" && (
            <select value={node.data[field.name] ?? field.default} onChange={(e) => setField(field.name, e.target.value)}>
              {field.options.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          )}
        </div>
      ))}

      <button className="studio-delete-btn" onClick={() => onDelete(node.id)}>
        Delete node
      </button>
    </div>
  );
}
