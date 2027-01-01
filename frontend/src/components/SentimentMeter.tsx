type SentimentMeterProps = {
  score?: number;
  size?: "large" | "small";
};

export function SentimentMeter({ score, size = "large" }: SentimentMeterProps) {
  const safeScore = score === undefined ? undefined : Math.min(1, Math.max(0, score));
  const description = safeScore === undefined
    ? "Sentiment scale. Negative below 40 percent, neutral from 40 to 60 percent, positive above 60 percent."
    : `Positive-class score ${(safeScore * 100).toFixed(1)} percent. Neutral band is 40 through 60 percent.`;

  return (
    <div className={`sentiment-meter ${size}`}>
      <div className="meter-track" role="img" aria-label={description}>
        <span className="meter-segment negative" />
        <span className="meter-segment neutral" />
        <span className="meter-segment positive" />
        {safeScore !== undefined && <span className="meter-marker" style={{ left: `${safeScore * 100}%` }} />}
      </div>
      <div className="meter-labels" aria-hidden="true">
        <span>Negative</span>
        <span className="meter-neutral-label">Neutral<br /><small>40–60%</small></span>
        <span>Positive</span>
      </div>
    </div>
  );
}
