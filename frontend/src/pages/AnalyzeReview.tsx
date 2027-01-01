import { ArrowRight, LoaderCircle, Sparkles, Trash2 } from "lucide-react";
import { useState, type FormEvent, type KeyboardEvent } from "react";
import { ApiError, predictReview } from "../api/client";
import { SentimentBadge } from "../components/Layout";
import { SentimentMeter } from "../components/SentimentMeter";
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
  const [apiOffline, setApiOffline] = useState(false);
  const [loading, setLoading] = useState(false);

  async function analyze() {
    setError("");
    setApiOffline(false);
    setResult(null);
    if (!text.trim()) return setError("Enter a movie review before analyzing.");
    if (text.length > MAX_REVIEW_LENGTH) return setError(`A review can contain at most ${MAX_REVIEW_LENGTH.toLocaleString()} characters.`);
    setLoading(true);
    try {
      const prediction = await predictReview(text);
      setResult(onSave(text, prediction));
    } catch (reason) {
      setApiOffline(reason instanceof ApiError && reason.status === 0);
      setError(reason instanceof Error ? reason.message : "Analysis could not be completed.");
    } finally {
      setLoading(false);
    }
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!loading) void analyze();
  }

  function handleShortcut(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && (event.metaKey || event.ctrlKey)) {
      event.preventDefault();
      if (!loading) void analyze();
    }
  }

  function chooseExample(example: string) {
    setText(example);
    setResult(null);
    setError("");
    setApiOffline(false);
  }

  function clearReview() {
    setText("");
    setError("");
    setApiOffline(false);
    setResult(null);
  }

  return (
    <div className="page-content analyze-page">
      <section className="analyze-workspace">
        <form className="review-composer" onSubmit={handleSubmit}>
          <div className="review-composer-heading">
            <h2>Write a review</h2>
            <span className="review-limit">Up to {MAX_REVIEW_LENGTH.toLocaleString()} characters</span>
          </div>
          <label className="sr-only" htmlFor="review-input">Movie review text</label>
          <textarea
            id="review-input"
            className="review-textarea"
            value={text}
            maxLength={MAX_REVIEW_LENGTH}
            onChange={(event) => {
              setText(event.target.value);
              setError("");
              setApiOffline(false);
              setResult(null);
            }}
            onKeyDown={handleShortcut}
            placeholder="What stayed with you after the credits?"
            aria-invalid={!!error}
            aria-describedby="review-meta review-error"
          />
          <div className="input-meta" id="review-meta">
            <span>Movie reviews, up to {MAX_REVIEW_LENGTH.toLocaleString()} characters</span>
            <span aria-live="polite">{text.length.toLocaleString()} / {MAX_REVIEW_LENGTH.toLocaleString()}</span>
          </div>

          <div className="examples-block">
            <span className="examples-label">Start with an example</span>
            <div className="example-actions">
              {examples.map((example) => (
                <button type="button" className="example-chip" key={example.label} onClick={() => chooseExample(example.text)} disabled={loading}>
                  {example.label}
                </button>
              ))}
            </div>
          </div>

          <div className="review-form-footer">
            <p className="shortcut-hint"><kbd>Ctrl</kbd><span>or</span><kbd>⌘</kbd><span>+</span><kbd>Enter</kbd><span>to analyze</span></p>
            <div className="composer-actions">
              <button className="secondary-button" type="button" onClick={clearReview} disabled={loading || (!text && !result && !error)}>
                <Trash2 aria-hidden="true" />Clear
              </button>
              <button className="primary-button" type="submit" disabled={loading}>
                {loading ? <LoaderCircle className="spin" aria-hidden="true" /> : <Sparkles aria-hidden="true" />}
                <span>{loading ? "Reading review" : "Analyze review"}</span>
                {!loading && <ArrowRight className="action-arrow" aria-hidden="true" />}
              </button>
            </div>
          </div>
          <div id="review-error" className="review-error-slot">
            {error && <div className="error-message" role="alert">{error}</div>}
          </div>
        </form>

        <aside className="prediction-panel" aria-live="polite" aria-busy={loading}>
          {loading ? (
            <div className="prediction-state loading-state" role="status">
              <LoaderCircle className="spin loading-icon" aria-hidden="true" />
              <h2>Reading the review</h2>
              <p>The saved model is comparing the wording with its learned patterns.</p>
            </div>
          ) : error ? (
            <div className={`prediction-state error-state${apiOffline ? " offline" : ""}`}>
              <span className="state-rule" aria-hidden="true" />
              <p className="result-kicker">{apiOffline ? "Connection" : "Review not analyzed"}</p>
              <h2>{apiOffline ? "Prediction service is offline" : "We couldn't analyze this review"}</h2>
              <p>{apiOffline ? "Check that the local API is running, then try again." : "Review the message by the text field and make an adjustment before trying again."}</p>
            </div>
          ) : result ? (
            <div className="prediction-result result-reveal">
              <p className="result-kicker">Your result</p>
              <div className="verdict-row"><SentimentBadge sentiment={result.sentiment} /></div>
              <p className="result-explanation">
                {result.sentiment === "neutral"
                  ? "The model isn't leaning strongly either way."
                  : result.sentiment === "positive"
                    ? "The review's wording leans positive."
                    : "The review's wording leans negative."}
              </p>
              <SentimentMeter score={result.score} />
              <div className="result-score-row">
                <span>Positive-class score</span>
                <strong>{(result.score * 100).toFixed(1)}%</strong>
              </div>
              {result.sentiment === "neutral" ? (
                <p className="neutral-explanation">Neutral is assigned when the positive-class score is from 40% through 60%. This is a threshold label, not a trained Neutral class.</p>
              ) : (
                <div className="confidence-detail"><span>Confidence</span><strong>{(result.confidence * 100).toFixed(1)}%</strong></div>
              )}
              <details className="review-details"><summary>View analyzed review</summary><p>{result.text}</p></details>
            </div>
          ) : (
            <div className="prediction-state empty-result">
              <p className="result-kicker">Your result</p>
              <h2>A closer read, in a moment.</h2>
              <p>Write a review to see which way its wording leans.</p>
              <SentimentMeter />
              <div className="empty-result-note"><span>40–60%</span><span>Neutral band</span></div>
              <p className="empty-model-note">The saved model has Positive and Negative classes. Neutral comes from the score thresholds.</p>
            </div>
          )}
        </aside>
      </section>
      <p className="page-footnote">Your review is sent to the local FastAPI service for prediction. Only successful results are saved in this browser.</p>
    </div>
  );
}
