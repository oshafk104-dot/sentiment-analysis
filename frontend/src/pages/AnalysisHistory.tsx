import { Download, Search, Trash2 } from "lucide-react";
import { useMemo, useState } from "react";
import { exportAnalysesCsv } from "../lib/csv";
import type { Analysis } from "../types";
import { EmptyState, SentimentBadge } from "../components/Layout";

export function AnalysisHistory({ history, onClear }: { history: Analysis[]; onClear: () => void }) {
  const [query, setQuery] = useState("");
  const filtered = useMemo(() => history.filter((entry) => entry.text.toLowerCase().includes(query.toLowerCase())), [history, query]);

  function clearHistory() {
    if (history.length && window.confirm(`Clear all ${history.length} locally stored analyses from this browser? This cannot be undone.`)) onClear();
  }

  function exportHistory() {
    const blob = new Blob(["\uFEFF", exportAnalysesCsv(filtered)], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "sentimentai-analysis-history.csv";
    anchor.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div className="page-content history-page">
      <section className="history-card panel-surface">
        <div className="history-intro"><div><div className="eyebrow">Browser storage</div><h2>Saved analyses</h2><p className="muted-copy">History is stored in localStorage in this browser on this device. It is not uploaded as history to the API.</p></div><div className="history-count"><strong>{history.length}</strong><span>total</span></div></div>
        {history.length > 0 && <div className="history-toolbar"><label className="search-field"><Search aria-hidden="true" /><span className="sr-only">Search history</span><input type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search review text" /></label><div className="toolbar-actions"><button className="secondary-button" type="button" onClick={exportHistory} disabled={!filtered.length}><Download />Export CSV</button><button className="danger-button" type="button" onClick={clearHistory}><Trash2 />Clear history</button></div></div>}
        {history.length === 0 ? <EmptyState title="No saved analyses yet">Completed single and batch predictions will appear here. Analyze a review to get started.</EmptyState> : filtered.length === 0 ? <EmptyState title="No matching reviews">Try a different search term to find a saved prediction.</EmptyState> : <div className="table-wrap"><table className="data-table history-table"><thead><tr><th>Review</th><th>Sentiment</th><th>Positive score</th><th>Confidence</th><th>Analyzed</th></tr></thead><tbody>{filtered.map((entry) => <tr key={entry.id}><td className="review-cell" title={entry.text}>{entry.text}</td><td><SentimentBadge sentiment={entry.sentiment} /></td><td className="numeric-cell">{entry.score.toFixed(3)}</td><td className="numeric-cell">{(entry.confidence * 100).toFixed(1)}%</td><td className="time-cell"><time dateTime={entry.timestamp}>{new Date(entry.timestamp).toLocaleString()}</time></td></tr>)}</tbody></table></div>}
      </section>
    </div>
  );
}
