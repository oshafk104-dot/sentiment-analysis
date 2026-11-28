import { Download, LoaderCircle, Search, Trash2 } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { ApiError, clearHistoryRecords, deleteHistoryRecord, getHistory, type HistoryRecord } from "../api/client";
import { exportAnalysesCsv } from "../lib/csv";
import { EmptyState, SentimentBadge } from "../components/Layout";

function isHistoryRecord(value: unknown): value is HistoryRecord {
  if (typeof value !== "object" || value === null) return false;
  const item = value as Partial<HistoryRecord>;
  return (typeof item.id === "string" || typeof item.id === "number") &&
    typeof item.review_text === "string" &&
    (item.sentiment === "positive" || item.sentiment === "negative" || item.sentiment === "neutral") &&
    typeof item.confidence === "number" && Number.isFinite(item.confidence) &&
    typeof item.positive_score === "number" && Number.isFinite(item.positive_score) &&
    typeof item.negative_score === "number" && Number.isFinite(item.negative_score) &&
    typeof item.created_at === "string";
}

export function AnalysisHistory() {
  const [history, setHistory] = useState<HistoryRecord[]>([]);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [busyId, setBusyId] = useState<string | number | null>(null);
  const [clearing, setClearing] = useState(false);
  const filtered = useMemo(() => history.filter((entry) => entry.review_text.toLowerCase().includes(query.toLowerCase())), [history, query]);

  useEffect(() => {
    let active = true;
    setLoading(true);
    getHistory().then((response) => {
      if (!Array.isArray(response) || !response.every(isHistoryRecord)) {
        throw new Error("The history API returned data in an unsupported format.");
      }
      if (active) setHistory(response);
    }).catch((reason: unknown) => {
      if (active) setError(reason instanceof Error ? reason.message : "History could not be loaded.");
    }).finally(() => {
      if (active) setLoading(false);
    });
    return () => { active = false; };
  }, []);

  function clearHistory() {
    if (!history.length || !window.confirm(`Delete all ${history.length} analyses from your account history? This cannot be undone.`)) return;
    setError("");
    setClearing(true);
    clearHistoryRecords().then(() => setHistory([])).catch((reason: unknown) => {
      setError(reason instanceof Error ? reason.message : "History could not be cleared.");
    }).finally(() => setClearing(false));
  }

  function deleteOne(id: string | number) {
    setError("");
    setBusyId(id);
    deleteHistoryRecord(id).then(() => setHistory((current) => current.filter((entry) => entry.id !== id))).catch((reason: unknown) => {
      const message = reason instanceof ApiError && reason.status === 404
        ? "This analysis is no longer available. Refresh the history list."
        : reason instanceof Error ? reason.message : "This analysis could not be deleted.";
      setError(message);
    }).finally(() => setBusyId(null));
  }

  function exportHistory() {
    const rows = filtered.map((entry) => ({
      text: entry.review_text,
      timestamp: entry.created_at,
      sentiment: entry.sentiment,
      score: entry.positive_score,
      confidence: entry.confidence,
    }));
    const blob = new Blob(["\uFEFF", exportAnalysesCsv(rows)], { type: "text/csv;charset=utf-8" });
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
        <div className="history-intro"><div><div className="eyebrow">Account history</div><h2>Saved analyses</h2><p className="muted-copy">These analyses are loaded from your account. Older browser history remains in local storage and is not changed here.</p></div><div className="history-count"><strong>{history.length}</strong><span>total</span></div></div>
        {error && <div className="error-message" role="alert">{error}</div>}
        {!loading && history.length > 0 && <div className="history-toolbar"><label className="search-field"><Search aria-hidden="true" /><span className="sr-only">Search history</span><input type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search review text" /></label><div className="toolbar-actions"><button className="secondary-button" type="button" onClick={exportHistory} disabled={!filtered.length}><Download />Export CSV</button><button className="danger-button" type="button" onClick={clearHistory} disabled={clearing || busyId !== null}>{clearing ? <LoaderCircle className="spin" /> : <Trash2 />}{clearing ? "Clearing…" : "Clear history"}</button></div></div>}
        {loading ? <div className="loading-strip" role="status"><LoaderCircle className="spin" />Loading account history…</div> : history.length === 0 ? <EmptyState title="No account history yet">Successful predictions made while signed in will appear here.</EmptyState> : filtered.length === 0 ? <EmptyState title="No matching reviews">Try a different search term to find an account analysis.</EmptyState> : <div className="table-wrap"><table className="data-table history-table"><thead><tr><th>Review</th><th>Sentiment</th><th>Positive score</th><th>Negative score</th><th>Confidence</th><th>Analyzed</th><th>Action</th></tr></thead><tbody>{filtered.map((entry) => <tr key={entry.id}><td className="review-cell" title={entry.review_text}>{entry.review_text}</td><td><SentimentBadge sentiment={entry.sentiment} /></td><td className="numeric-cell">{entry.positive_score.toFixed(3)}</td><td className="numeric-cell">{entry.negative_score.toFixed(3)}</td><td className="numeric-cell">{(entry.confidence * 100).toFixed(1)}%</td><td className="time-cell"><time dateTime={entry.created_at}>{new Date(entry.created_at).toLocaleString()}</time></td><td><button className="icon-button danger-icon-button" type="button" aria-label={`Delete analysis ${entry.id}`} title="Delete analysis" disabled={busyId !== null || clearing} onClick={() => deleteOne(entry.id)}>{busyId === entry.id ? <LoaderCircle className="spin" /> : <Trash2 />}</button></td></tr>)}</tbody></table></div>}
      </section>
    </div>
  );
}
