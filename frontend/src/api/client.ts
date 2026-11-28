import type { Health, Prediction, Sentiment } from "../types";
import { AUTH_EXPIRED_EVENT, clearAccessToken, getUsableAccessToken } from "../auth/tokenStorage";

export { AUTH_EXPIRED_EVENT };

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

type AuthMode = "none" | "optional" | "required";

export type LoginResponse = {
  access_token: string;
  token_type: "bearer";
  expires_in: number;
};

export type HistoryRecord = {
  id: string | number;
  batch_id: unknown;
  review_text: string;
  sentiment: Sentiment;
  confidence: number;
  positive_score: number;
  negative_score: number;
  created_at: string;
};

async function request<T>(path: string, init?: RequestInit, authMode: AuthMode = "optional"): Promise<T> {
  const token = authMode === "none" ? null : getUsableAccessToken();
  if (authMode === "required" && !token) {
    window.dispatchEvent(new Event(AUTH_EXPIRED_EVENT));
    throw new ApiError("Please sign in to continue.", 401);
  }

  let response: Response;
  try {
    const headers = new Headers(init?.headers);
    if (!headers.has("Content-Type")) headers.set("Content-Type", "application/json");
    if (token) headers.set("Authorization", `Bearer ${token}`);
    response = await fetch(path, {
      ...init,
      headers,
    });
  } catch {
    throw new ApiError(
      "Could not connect to the SentimentAI API. Check that the backend is running.",
      0,
    );
  }

  const payload: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    if (response.status === 401 && token) {
      clearAccessToken();
      window.dispatchEvent(new Event(AUTH_EXPIRED_EVENT));
    }
    const detail =
      typeof payload === "object" && payload !== null && "detail" in payload
        ? (payload as { detail: unknown }).detail
        : null;
    const detailMessage = Array.isArray(detail)
      ? detail.map((item) => (typeof item === "object" && item && "msg" in item ? String(item.msg) : "Invalid request.")).join(" ")
      : typeof detail === "string"
        ? detail
        : null;
    const message = response.status === 401
      ? "Your session has expired. Please sign in again."
      : response.status === 404
        ? "This record could not be found or is not available to your account."
        : response.status === 409
          ? "An account with this email already exists."
          : response.status === 422
            ? detailMessage || "Please check the information and try again."
            : response.status === 503
              ? "The service is temporarily unavailable. Please try again later."
              : detailMessage || `Request failed (${response.status}).`;
    throw new ApiError(message, response.status);
  }
  return payload as T;
}

export function getHealth(): Promise<Health> {
  return request<Health>("/api/health", { headers: {} }, "none");
}

export async function registerAccount(name: string, email: string, password: string): Promise<void> {
  await request<unknown>("/api/auth/register", {
    method: "POST",
    body: JSON.stringify({ name, email, password }),
  }, "none");
}

export function loginAccount(email: string, password: string): Promise<LoginResponse> {
  return request<LoginResponse>("/api/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  }, "none");
}

export function getCurrentUser(): Promise<unknown> {
  return request<unknown>("/api/auth/me", undefined, "required");
}

export async function logoutAccount(): Promise<void> {
  await request<void>("/api/auth/logout", { method: "POST" }, "required");
}

export function getHistory(): Promise<HistoryRecord[]> {
  return request<HistoryRecord[]>("/api/history", undefined, "required");
}

export async function deleteHistoryRecord(id: string | number): Promise<void> {
  await request<void>(`/api/history/${encodeURIComponent(String(id))}`, { method: "DELETE" }, "required");
}

export async function clearHistoryRecords(): Promise<void> {
  await request<void>("/api/history", { method: "DELETE" }, "required");
}

// The batch-history response fields are not in this branch's contract copy.
// Keep the endpoint access isolated and opaque until the schema is supplied.
export function getBatches(): Promise<unknown> {
  return request<unknown>("/api/batches", undefined, "required");
}

export function getBatch(id: string | number): Promise<unknown> {
  return request<unknown>(`/api/batches/${encodeURIComponent(String(id))}`, undefined, "required");
}

export function predictReview(text: string): Promise<Prediction> {
  return request<Prediction>("/api/predict", {
    method: "POST",
    body: JSON.stringify({ text }),
  }, "optional");
}

export async function predictBatch(texts: string[]): Promise<Prediction[]> {
  const response = await request<{ results: Prediction[] }>("/api/predict/batch", {
    method: "POST",
    body: JSON.stringify({ texts }),
  }, "optional");
  return response.results;
}
