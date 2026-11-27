import type { Analysis } from "../types";

const HISTORY_KEY = "sentimentai.analysis-history.v1";

export function loadHistory(): Analysis[] {
  try {
    const stored: unknown = JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]");
    if (!Array.isArray(stored)) return [];
    return stored.filter(isAnalysis);
  } catch {
    return [];
  }
}

export function saveHistory(history: Analysis[]): void {
  try {
    localStorage.setItem(HISTORY_KEY, JSON.stringify(history));
  } catch {
    // The UI still works for this session if browser storage is unavailable.
  }
}

function isAnalysis(value: unknown): value is Analysis {
  if (typeof value !== "object" || value === null) return false;
  const item = value as Partial<Analysis>;
  return (
    typeof item.id === "string" &&
    typeof item.text === "string" &&
    typeof item.timestamp === "string" &&
    (item.sentiment === "positive" || item.sentiment === "negative" || item.sentiment === "neutral") &&
    typeof item.score === "number" &&
    Number.isFinite(item.score) &&
    typeof item.confidence === "number" &&
    Number.isFinite(item.confidence)
  );
}
