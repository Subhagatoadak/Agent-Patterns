import React from "react";

export default function RunPanel({ running, dryRun, setDryRun, onRun, onStop, log, summary }) {
  return (
    <div className="studio-run-panel">
      <div className="studio-run-controls">
        <label className="studio-dry-run-toggle">
          <input type="checkbox" checked={dryRun} onChange={(e) => setDryRun(e.target.checked)} disabled={running} />
          Dry run (no API calls/cost)
        </label>
        {!running ? (
          <button className="studio-run-btn" onClick={onRun}>
            ▶ Run
          </button>
        ) : (
          <button className="studio-stop-btn" onClick={onStop}>
            ■ Stop
          </button>
        )}
      </div>

      {summary && (
        <div className="studio-summary">
          <div>
            <strong>Final answer:</strong>
            <pre>{summary.final_answer || "(empty)"}</pre>
          </div>
          <div className="studio-summary-stats">
            <span>{summary.num_llm_calls} LLM calls</span>
            <span>{summary.total_tokens} tokens</span>
            <span>{summary.total_latency_s}s</span>
            {summary.dry_run && <span className="studio-dry-run-badge">DRY RUN</span>}
          </div>
        </div>
      )}

      <div className="studio-log">
        {log.map((line, i) => (
          <div key={i} className={`studio-log-line studio-log-${line.level}`}>
            {line.text}
          </div>
        ))}
      </div>
    </div>
  );
}
