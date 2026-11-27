import type { Analysis, Prediction } from "../types";

export const MAX_REVIEW_LENGTH = 5000;
export const MAX_BATCH_REVIEWS = 20;

export function parseReviewCsv(source: string): string[] {
  const rows: string[][] = [];
  let row: string[] = [];
  let value = "";
  let quoted = false;
  let afterQuote = false;
  const csv = source.replace(/^\uFEFF/, "");

  for (let i = 0; i < csv.length; i += 1) {
    const char = csv[i];
    if (quoted) {
      if (char === '"' && csv[i + 1] === '"') {
        value += '"';
        i += 1;
      } else if (char === '"') {
        quoted = false;
        afterQuote = true;
      } else {
        value += char;
      }
      continue;
    }

    if (afterQuote && char !== "," && char !== "\r" && char !== "\n" && char !== " " && char !== "\t") {
      throw new Error("The CSV has unexpected text after a quoted field.");
    }
    if (char === '"' && value.length === 0) {
      quoted = true;
      afterQuote = false;
    } else if (char === ",") {
      row.push(value);
      value = "";
      afterQuote = false;
    } else if (char === "\r" || char === "\n") {
      if (char === "\r" && csv[i + 1] === "\n") i += 1;
      row.push(value);
      if (row.some((cell) => cell.trim())) rows.push(row);
      row = [];
      value = "";
      afterQuote = false;
    } else if (!afterQuote || (char !== " " && char !== "\t")) {
      value += char;
    }
  }
  if (quoted) throw new Error("The CSV contains an unclosed quoted field.");
  row.push(value);
  if (row.some((cell) => cell.trim())) rows.push(row);
  if (!rows.length) throw new Error("The CSV contains no reviews.");

  const reviewColumn = rows[0].findIndex((cell) => cell.trim().toLowerCase() === "review");
  if (reviewColumn < 0) throw new Error('Include a column named "review" in your CSV.');
  const reviews = rows.slice(1).map((cells) => cells[reviewColumn]?.trim() || "").filter(Boolean);
  if (!reviews.length) throw new Error("The CSV contains no reviews.");
  validateReviewList(reviews);
  return reviews;
}

export function parseManualReviews(source: string): string[] {
  const reviews = source
    .split(/^\s*---\s*$/m)
    .map((review) => review.trim())
    .filter(Boolean);
  if (!reviews.length) throw new Error("Enter at least one review to analyze.");
  validateReviewList(reviews);
  return reviews;
}

function validateReviewList(reviews: string[]): void {
  if (reviews.length > MAX_BATCH_REVIEWS) {
    throw new Error(`A batch can contain at most ${MAX_BATCH_REVIEWS} reviews.`);
  }
  const tooLongIndex = reviews.findIndex((review) => review.length > MAX_REVIEW_LENGTH);
  if (tooLongIndex >= 0) {
    throw new Error(`Review ${tooLongIndex + 1} exceeds ${MAX_REVIEW_LENGTH.toLocaleString()} characters.`);
  }
}

function csvCell(value: string | number): string {
  const text = String(value);
  return /[",\r\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
}

export function exportAnalysesCsv(rows: Array<Analysis | (Prediction & { text: string; timestamp: string })>): string {
  const header = ["review", "sentiment", "score", "confidence", "timestamp"];
  return [
    header.map(csvCell).join(","),
    ...rows.map((row) =>
      [row.text, row.sentiment, row.score, row.confidence, row.timestamp].map(csvCell).join(","),
    ),
  ].join("\r\n");
}
