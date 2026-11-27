import { ArrowDownRight, ArrowUpRight, Minus } from "lucide-react";

export function AboutModel() {
  return (
    <div className="page-content about-page">
      <section className="model-overview">
        <div className="model-overview-copy"><div className="eyebrow">Classifier</div><h2>Logistic Regression<br /><span>with TF-IDF features</span></h2><p>SentimentAI classifies IMDb movie reviews with a binary model. TF-IDF represents word importance; Logistic Regression estimates the probability of the positive class.</p></div>
        <div className="model-spec"><div><span>Features</span><strong>Unigrams + bigrams</strong></div><div><span>Vocabulary cap</span><strong>50,000 features</strong></div><div><span>Trained classes</span><strong>Positive · Negative</strong></div></div>
      </section>

      <section className="dataset-section"><div className="section-heading"><div><div className="eyebrow">IMDb 50K</div><h2>Dataset and split</h2></div><span className="count-label">80 / 20 stratified split</span></div>
        <div className="dataset-flow"><div className="dataset-step"><span className="step-label">Source</span><strong>50,000</strong><span>labeled reviews</span></div><ArrowDownRight className="flow-arrow" aria-hidden="true" /><div className="dataset-step"><span className="step-label">After deduplication</span><strong>49,582</strong><span>418 duplicates removed</span></div><ArrowDownRight className="flow-arrow" aria-hidden="true" /><div className="split-values"><div className="dataset-step"><span className="step-label">Training</span><strong>39,665</strong><span>reviews · 80%</span></div><div className="dataset-step"><span className="step-label">Test</span><strong>9,917</strong><span>reviews · 20%</span></div></div></div>
      </section>

      <section className="evaluation-section"><div className="evaluation-head"><div><div className="eyebrow">Held-out evaluation</div><h2>90.51% accuracy</h2><p>Measured on the 9,917-review test split. This is an evaluation result, not a guarantee for individual predictions.</p></div><div className="accuracy-mark">90.51<span>%</span></div></div>
        <div className="table-wrap"><table className="data-table evaluation-table"><thead><tr><th>Class</th><th>Precision</th><th>Recall</th><th>F1-score</th><th>Support</th></tr></thead><tbody><tr><td>Negative</td><td>91.70%</td><td>89.01%</td><td>90.33%</td><td>4,940</td></tr><tr><td>Positive</td><td>89.40%</td><td>92.00%</td><td>90.68%</td><td>4,977</td></tr><tr className="macro-row"><td>Macro average</td><td>90.55%</td><td>90.51%</td><td>90.51%</td><td>9,917</td></tr></tbody></table></div>
      </section>

      <section className="threshold-section"><div><div className="eyebrow">Decision thresholds</div><h2>Three labels, two trained classes</h2><p>The model is trained on positive and negative reviews only. Neutral is assigned from the positive-class score; it is not a third model class.</p></div><div className="threshold-rows"><div><ArrowUpRight className="positive-icon" /><span>Above 0.60</span><strong>Positive</strong></div><div><Minus /><span>0.40 through 0.60</span><strong>Neutral</strong></div><div><ArrowDownRight className="negative-icon" /><span>Below 0.40</span><strong>Negative</strong></div></div></section>
    </div>
  );
}
