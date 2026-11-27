import { ArrowDownToLine, FileSpreadsheet, LoaderCircle, Upload } from "lucide-react";
import { useMemo, useRef, useState } from "react";
import { predictBatch } from "../api/client";
import { SentimentBadge } from "../components/Layout";
import { exportAnalysesCsv, MAX_BATCH_REVIEWS, MAX_REVIEW_LENGTH, parseManualReviews, parseReviewCsv } from "../lib/csv";
import type { Analysis, Prediction } from "../types";

type BatchRow = Prediction & { text: string; timestamp: string };

export function BatchAnalysis({ onSaveBatch }: { onSaveBatch: (rows: Array<{ text: string; prediction: Prediction; timestamp: string }>) => void }) {
  const [manual, setManual] = useState("");
  const [fileReviews, setFileReviews] = useState<string[] | null>(null);
  const [fileName, setFileName] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<BatchRow[] | null>(null);
  const fileInput = useRef<HTMLInputElement>(null);

  const reviews = useMemo(() => {
    try {
      return fileReviews ?? (manual.trim() ? parseManualReviews(manual) : []);
    } catch {
      return [];
    }
  }, [fileReviews, manual]);

  function parseError() {
    try {
      if (fileReviews) return "";
      if (!manual.trim()) return "";
      parseManualReviews(manual);
      return "";
    } catch (reason) {
      return reason instanceof Error ? reason.message : "Could not read those reviews.";
    }
  }

  async function readFile(file: File | undefined) {
    setResults(null);
    setError("");
    if (!file) return;
    try {
      const parsed = parseReviewCsv(await file.text());
      setFileReviews(parsed);
      setFileName(file.name);
      setManual("");
    } catch (reason) {
      setFileReviews(null);
      setFileName("");
      setError(reason instanceof Error ? reason.message : "Could not read this CSV file.");
    }
  }

  async function analyze() {
    const issue = parseError();
    if (issue) return setError(issue);
    if (!reviews.length) return setError("Enter reviews or choose a CSV file first.");
    setError("");
    setResults(null);
    setLoading(true);
    try {
      const predictions = await predictBatch(reviews);
      if (predictions.length !== reviews.length) throw new Error("The API returned an incomplete batch.");
      const timestamp = new Date().toISOString();
      const rows = predictions.map((prediction, index) => ({ ...prediction, text: reviews[index], timestamp }));
      setResults(rows);
      onSaveBatch(rows.map(({ text, timestamp: rowTimestamp, ...prediction }) => ({ text, prediction, timestamp: rowTimestamp })));
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Batch analysis could not be completed.");
    } finally {
      setLoading(false);
    }
  }

  function exportResults() {
    if (!results) return;
    const blob = new Blob(["\uFEFF", exportAnalysesCsv(results)], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "sentimentai-batch-results.csv";
    anchor.click();
    URL.revokeObjectURL(url);
  }

  const currentError = error || parseError();
  const sentimentCounts = results ? ["positive", "negative", "neutral"].map((sentiment) => ({
    sentiment,
    count: results.filter((row) => row.sentiment === sentiment).length,
  })) : [];

  return (
    <div className="page-content batch-page">
      <section className="batch-composer panel-surface">
        <div className="batch-input-grid">
          <div className="batch-manual">
            <div className="pane-heading"><div><div className="eyebrow">Manual input</div><h2>Paste reviews</h2></div><span className="limit-label">{MAX_BATCH_REVIEWS} max</span></div>
            <label className="sr-only" htmlFor="batch-reviews">Reviews separated by a line with three dashes</label>
            <textarea id="batch-reviews" className="batch-textarea" value={manual} disabled={fileReviews !== null || loading} onChange={(event) => { setManual(event.target.value); setResults(null); setError(""); }} placeholder={`Paste a review here…\n\n---\n\nPaste another review here…`} />
            <p className="field-help">Separate reviews with a line containing <code>---</code>. Each review can contain up to {MAX_REVIEW_LENGTH.toLocaleString()} characters.</p>
          </div>
          <div className="batch-upload">
            <div className="eyebrow">CSV upload</div>
            <h2>Choose a review file</h2>
            <p className="muted-copy">Use a UTF-8 CSV with a <code>review</code> column. Quoted fields and commas are supported.</p>
            <input ref={fileInput} className="sr-only" type="file" accept=".csv,text/csv" onChange={(event) => void readFile(event.target.files?.[0])} />
            <button type="button" className="upload-button" onClick={() => fileInput.current?.click()} disabled={loading}><Upload /><span>{fileName || "Choose CSV file"}</span><FileSpreadsheet className="upload-trailing" /></button>
            {fileReviews && <div className="file-ready"><span className="status-dot ready" />{fileReviews.length} reviews loaded <button type="button" onClick={() => { setFileReviews(null); setFileName(""); if (fileInput.current) fileInput.current.value = ""; }}>Remove</button></div>}
          </div>
        </div>
        <div className="batch-footer"><div className="batch-count"><strong>{reviews.length}</strong> / {MAX_BATCH_REVIEWS} reviews ready</div><button type="button" className="primary-button batch-submit" onClick={() => void analyze()} disabled={loading || reviews.length === 0 || !!currentError}>{loading ? <LoaderCircle className="spin" /> : <FileSpreadsheet />}<span>{loading ? "Analyzing batch…" : "Analyze batch"}</span></button></div>
        {currentError && <div className="error-message" role="alert">{currentError}</div>}
      </section>

      {loading && <div className="loading-strip" role="status"><LoaderCircle className="spin" />Analyzing {reviews.length} reviews with the saved model…</div>}
      {results && <section className="batch-results">
        <div className="results-heading"><div><div className="eyebrow">Completed prediction</div><h2>Batch results <span className="count-label">{results.length} reviews</span></h2></div><button type="button" className="secondary-button" onClick={exportResults}><ArrowDownToLine />Export CSV</button></div>
        <div className="batch-summary" aria-label="Predicted sentiment counts">{sentimentCounts.map(({ sentiment, count }) => <div className="batch-summary-item" key={sentiment}><span className={`status-dot ${sentiment}`} /><span>{sentiment[0].toUpperCase() + sentiment.slice(1)}</span><strong>{count}</strong></div>)}</div>
        <div className="table-wrap"><table className="data-table"><thead><tr><th>#</th><th>Review</th><th>Sentiment</th><th>Positive score</th><th>Confidence</th></tr></thead><tbody>{results.map((row, index) => <tr key={`${index}-${row.text.slice(0, 12)}`}><td className="row-index">{String(index + 1).padStart(2, "0")}</td><td className="review-cell" title={row.text}>{row.text}</td><td><SentimentBadge sentiment={row.sentiment} /></td><td className="numeric-cell">{row.score.toFixed(3)}</td><td className="numeric-cell">{(row.confidence * 100).toFixed(1)}%</td></tr>)}</tbody></table></div>
        <p className="page-footnote">Results preserve the order of the submitted reviews. Neutral is threshold-derived, not a separately trained class.</p>
      </section>}
    </div>
  );
}
