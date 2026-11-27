import { ArrowRight, Clock3, Film, Gauge, Layers3 } from "lucide-react";
import { EmptyState, SentimentBadge } from "../components/Layout";
import type { Analysis, Page, Sentiment } from "../types";

const metrics = [
  { label: "Source reviews", value: "50,000", note: "IMDb labeled reviews", icon: Film },
  { label: "After deduplication", value: "49,582", note: "418 duplicate reviews removed", icon: Layers3 },
  { label: "Training set", value: "39,665", note: "80% stratified split", icon: Gauge },
  { label: "Held-out accuracy", value: "90.51%", note: "9,917 test reviews", icon: Clock3 },
];

const sentiments: Sentiment[] = ["positive", "negative", "neutral"];

export function Dashboard({ history, onNavigate }: { history: Analysis[]; onNavigate: (page: Page) => void }) {
  const counts = sentiments.map((sentiment) => ({ sentiment, count: history.filter((row) => row.sentiment === sentiment).length }));
  return (
    <div className="page-content dashboard-page">
      <section className="metrics-grid" aria-label="Dataset and evaluation metrics">
        {metrics.map(({ label, value, note, icon: Icon }) => (
          <article className="metric-card" key={label}>
            <div className="metric-top"><span className="metric-label">{label}</span><Icon aria-hidden="true" /></div>
            <strong className="metric-value">{value}</strong>
            <span className="metric-note">{note}</span>
          </article>
        ))}
      </section>

      <div className="editorial-rule"><span>ACTIVITY</span><span>{history.length ? `${history.length} saved ${history.length === 1 ? "analysis" : "analyses"}` : "No saved analyses"}</span></div>

      {history.length === 0 ? (
        <section className="dashboard-empty-layout">
          <EmptyState title="Your analysis history starts here">
            Successful predictions appear in this browser once you analyze a review. Dataset figures above describe the model evaluation; they are not session activity.
          </EmptyState>
          <div className="dashboard-entry">
            <div className="eyebrow">Start with a review</div>
            <h2>See what the model detects.</h2>
            <p>Enter a movie review to receive its sentiment, positive-class score, and confidence.</p>
            <button className="text-action" type="button" onClick={() => onNavigate("Analyze Review")}>Analyze a review <ArrowRight aria-hidden="true" /></button>
          </div>
        </section>
      ) : (
        <section className="activity-grid">
          <article className="activity-panel distribution-panel">
            <div className="section-heading"><div><div className="eyebrow">This browser</div><h2>Sentiment distribution</h2></div><span className="count-label">{history.length} total</span></div>
            <p className="muted-copy">A breakdown of successful predictions saved locally.</p>
            <div className="distribution-list">
              {counts.map(({ sentiment, count }) => (
                <div className="distribution-row" key={sentiment}>
                  <div className="distribution-meta"><span className="distribution-name"><span className={`status-dot ${sentiment}`} />{sentiment[0].toUpperCase() + sentiment.slice(1)}</span><span>{count} · {history.length ? Math.round(count / history.length * 100) : 0}%</span></div>
                  <div className="distribution-track"><span className={sentiment} style={{ width: `${count / history.length * 100}%` }} /></div>
                </div>
              ))}
            </div>
            <p className="footnote">Neutral uses the positive-class threshold; it is not a separately trained class.</p>
          </article>
          <article className="activity-panel recent-panel">
            <div className="section-heading"><div><div className="eyebrow">Latest results</div><h2>Recent analyses</h2></div><button type="button" className="text-action compact" onClick={() => onNavigate("Analysis History")}>View history <ArrowRight aria-hidden="true" /></button></div>
            <div className="recent-list">
              {history.slice(0, 5).map((row) => <div className="recent-row" key={row.id}>
                <div className="recent-review"><strong>{row.text.replace(/\s+/g, " ")}</strong><time dateTime={row.timestamp}>{new Date(row.timestamp).toLocaleString()}</time></div>
                <SentimentBadge sentiment={row.sentiment} />
              </div>)}
            </div>
          </article>
        </section>
      )}
      <p className="page-footnote">Model facts are from the saved IMDb dataset and held-out evaluation report. Analysis activity is stored in this browser only.</p>
    </div>
  );
}
