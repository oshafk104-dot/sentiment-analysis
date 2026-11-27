import type { Health, Prediction } from "../types";

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, {
      ...init,
      headers: { "Content-Type": "application/json", ...init?.headers },
    });
  } catch {
    throw new ApiError(
      "Could not connect to the SentimentAI API. Check that the backend is running.",
      0,
    );
  }

  const payload: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const detail =
      typeof payload === "object" && payload !== null && "detail" in payload
        ? (payload as { detail: unknown }).detail
        : null;
    const message = Array.isArray(detail)
      ? detail.map((item) => (typeof item === "object" && item && "msg" in item ? String(item.msg) : "Invalid request.")).join(" ")
      : typeof detail === "string"
        ? detail
        : `Request failed (${response.status}).`;
    throw new ApiError(message, response.status);
  }
  return payload as T;
}

export function getHealth(): Promise<Health> {
  return request<Health>("/api/health", { headers: {} });
}

export function predictReview(text: string): Promise<Prediction> {
  return request<Prediction>("/api/predict", {
    method: "POST",
    body: JSON.stringify({ text }),
  });
}

export async function predictBatch(texts: string[]): Promise<Prediction[]> {
  const response = await request<{ results: Prediction[] }>("/api/predict/batch", {
    method: "POST",
    body: JSON.stringify({ texts }),
  });
  return response.results;
}
