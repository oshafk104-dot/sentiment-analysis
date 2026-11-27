import { ArrowRight, LoaderCircle, Sparkles, Trash2 } from "lucide-react";
import { useState } from "react";
import { predictReview } from "../api/client";
import { EmptyState, SentimentBadge } from "../components/Layout";
import { MAX_REVIEW_LENGTH } from "../lib/csv";
import type { Analysis, Prediction } from "../types";

const examples = [
  { label: "Positive example", text: "This movie was absolutely fantastic and wonderful. I loved every moment of it." },
  { label: "Negative example", text: "This movie was terrible, boring and disappointing. I hated every minute of it." },
  { label: "Neutral example", text: "A man enters a room and sits at a table. He reads a letter, looks out the window, and leaves. Later, another person enters the same room and places a book on the table." },
];

export function AnalyzeReview({ onSave }: { onSave: (text: string, prediction: Prediction) => Analysis }) {
  const [text, setText] = useState("");
  const [result, setResult] = useState<Analysis | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function analyze() {
    setError("");
    setResult(null);
    if (!text.trim()) return setError("Enter a movie review before analyzing.");
    if (text.length > MAX_REVIEW_LENGTH) return setError(`A review can contain at most ${MAX_REVIEW_LENGTH.toLocaleString()} characters.`);
    setLoading(true);
    try {
      const prediction = await predictReview(text);
      setResult(onSave(text, prediction));
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Analysis could not be completed.");
    } finally {
      setLoading(false);
    }
  }

  function chooseExample(example: string) {
    setText(example);
    setResult(null);
    setError("");
  }

  return (
    <div className="page-content analyze-page">
      <section className="composer-workspace">
        <div className="composer-pane">
          <div className="pane-heading"><div><div className="eyebrow">Review input</div><h2>Movie review</h2></div><span className="limit-label">Up to 5,000 characters</span></div>
          <label className="sr-only" htmlFor="review-input">Movie review text</label>
          <textarea id="review-input" className="review-textarea" value={text} maxLength={MAX_REVIEW_LENGTH} onChange={(event) => { setText(event.target.value); setError(""); setResult(null); }} placeholder="Paste or write a movie review…" aria-invalid={!!error} aria-describedby="review-meta review-error" />
          <div className="input-meta" id="review-meta"><span>English-language reviews</span><span>{text.length.toLocaleString()} / {MAX_REVIEW_LENGTH.toLocaleString()}</span></div>
          <div className="examples-block"><span className="examples-label">Try a real prediction</span><div className="example-actions">{examples.map((example) => <button type="button" className="example-chip" key={example.label} onClick={() => chooseExample(example.text)}>{example.label}</button>)}</div></div>
          {error && <div className="error-message" id="review-error" role="alert">{error}</div>}
          <div className="composer-actions"><button type="button" className="primary-button" onClick={analyze} disabled={loading}>{loading ? <LoaderCircle className="spin" /> : <Sparkles />}<span>{loading ? "Analyzing…" : "Analyze review"}</span>{!loading && <ArrowRight className="action-arrow" />}</button><button type="button" className="secondary-button" onClick={() => { setText(""); setError(""); setResult(null); }} disabled={loading}><Trash2 />Clear</button></div>
        </div>

        <aside className="result-pane" aria-live="polite">
          <div className="pane-heading"><div><div className="eyebrow">Model output</div><h2>Prediction</h2></div>{result && <SentimentBadge sentiment={result.sentiment} />}</div>
          {loading ? <div className="result-placeholder"><LoaderCircle className="spin" /><h3>Analyzing review</h3><p>The saved Logistic Regression model is processing this text.</p></div> : error ? <div className="result-error"><EmptyState title="Prediction unavailable">Check the message beside the review field, then try again when the API is ready.</EmptyState></div> : result ? <div className="prediction-result">
            <div className="score-line"><span>Positive-class score</span><strong>{(result.score * 100).toFixed(1)}%</strong></div>
            <div className="score-scale" role="img" aria-label={`Positive-class score ${(result.score * 100).toFixed(1)} percent`}><span className={`score-fill ${result.sentiment}`} style={{ width: `${result.score * 100}%` }} /><span className="threshold-marker lower" /><span className="threshold-marker upper" /></div>
            <div className="scale-labels"><span>0%</span><span>40%</span><span>60%</span><span>100%</span></div>
            <div className="score-line confidence-line"><span>Confidence</span><strong>{(result.confidence * 100).toFixed(1)}%</strong></div>
            {result.sentiment === "neutral" && <p className="neutral-note">Neutral is threshold-derived from a score between 0.40 and 0.60; confidence is not a neutral-class probability.</p>}
            <details className="review-details"><summary>View analyzed review</summary><p>{result.text}</p></details>
          </div> : <div className="result-placeholder"><div className="result-placeholder-mark"><Sparkles /></div><h3>Your result will appear here</h3><p>Submit a review to see the model’s sentiment, positive-class score, and confidence.</p><div className="threshold-summary"><span>Positive <b>&gt; 0.60</b></span><span>Neutral <b>0.40–0.60</b></span><span>Negative <b>&lt; 0.40</b></span></div><p className="footnote">Neutral is threshold-derived, not a separately trained class.</p></div>}
        </aside>
      </section>
      <p className="page-footnote">Your review is sent to the local FastAPI service for prediction. Only successful results are saved in this browser.</p>
    </div>
  );
}
