const TOKEN_KEY = "sentimentai.access-token.v1";
const EXPIRES_AT_KEY = "sentimentai.access-token-expires-at.v1";
export const AUTH_EXPIRED_EVENT = "sentimentai:auth-expired";

export class TokenStorageError extends Error {
  constructor() {
    super("This browser session cannot store an access token. Enable session storage and try again.");
    this.name = "TokenStorageError";
  }
}

export function saveAccessToken(token: string, expiresInSeconds: number): void {
  if (!isValidJwt(token) || !Number.isFinite(expiresInSeconds) || expiresInSeconds <= 0) {
    throw new Error("The authentication service returned an invalid access token.");
  }

  const expiresAt = Date.now() + expiresInSeconds * 1000;
  try {
    sessionStorage.setItem(TOKEN_KEY, token);
    sessionStorage.setItem(EXPIRES_AT_KEY, String(expiresAt));
  } catch {
    clearAccessToken();
    throw new TokenStorageError();
  }
}

export function getUsableAccessToken(): string | null {
  try {
    const token = sessionStorage.getItem(TOKEN_KEY);
    const expiry = Number(sessionStorage.getItem(EXPIRES_AT_KEY));
    if (!token) return null;
    if (!isValidJwt(token) || !Number.isFinite(expiry) || Date.now() >= expiry || isJwtExpired(token)) {
      clearAccessToken();
      window.dispatchEvent(new Event(AUTH_EXPIRED_EVENT));
      return null;
    }
    return token;
  } catch {
    return null;
  }
}

export function clearAccessToken(): void {
  try {
    sessionStorage.removeItem(TOKEN_KEY);
    sessionStorage.removeItem(EXPIRES_AT_KEY);
  } catch {
    // In-memory auth state is still cleared if browser storage is unavailable.
  }
}

function isValidJwt(token: string): boolean {
  const parts = token.split(".");
  if (parts.length !== 3 || parts.some((part) => !part)) return false;
  return readJwtExpiry(token) !== null;
}

function isJwtExpired(token: string): boolean {
  const expiry = readJwtExpiry(token);
  return expiry === null || Date.now() >= expiry * 1000;
}

function readJwtExpiry(token: string): number | null {
  try {
    const payloadSegment = token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
    const payload = JSON.parse(atob(payloadSegment.padEnd(Math.ceil(payloadSegment.length / 4) * 4, "="))) as { exp?: unknown };
    return typeof payload.exp === "number" && Number.isFinite(payload.exp) ? payload.exp : null;
  } catch {
    return null;
  }
}
