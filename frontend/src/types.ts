export type Page =
  | "Dashboard"
  | "Analyze Review"
  | "Batch Analysis"
  | "Analysis History"
  | "About Model";

export type Sentiment = "positive" | "negative" | "neutral";

export type Prediction = {
  sentiment: Sentiment;
  score: number;
  confidence: number;
};

export type Analysis = Prediction & {
  id: string;
  text: string;
  timestamp: string;
};

export type Health = { status: "ok"; model: "ready" };
