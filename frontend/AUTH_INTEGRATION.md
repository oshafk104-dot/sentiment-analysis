# Authentication and history integration

The frontend follows the Stage 2 API behavior supplied in the task. `docs/API_CONTRACT.md` is not present in this branch, and the auth/database backend routes are not included in `origin/main`, so these changes are implemented against the supplied contract and have not been verified against Person 3's backend.

## Authentication

- Registration posts `{ name, email, password }` to `/api/auth/register`. It does not store a token. On success, the user returns to Login with a confirmation message.
- Login posts `{ email, password }` to `/api/auth/login`, checks the bearer response, and stores the access token in `sessionStorage`.
- The frontend checks the token's JWT shape and expiry claim plus the returned `expires_in` before attaching it. Only the backend can verify the JWT signature; if a request with a token receives 401, the token and in-memory auth state are cleared and the user is sent to Login.
- On startup, a stored token is verified through `/api/auth/me`. The user response remains opaque in frontend state because no user fields are needed by the current UI.
- Logout calls `/api/auth/logout` and discards the local token even if the endpoint fails; the backend token is stateless and is not revoked.
- Passwords exist only in the form state while a request is in progress. They are never persisted.

## Token storage trade-offs

`sessionStorage` keeps the access token for the current tab session and clears it when that session ends. This avoids long-lived persistence in `localStorage`, but JavaScript running on the page can still read it, so an XSS flaw could expose the token. The frontend limits this window by not persisting passwords, checking expiry before attaching the token, and clearing it after a 401. The server remains responsible for signature verification and authorization.

## History

Signed-in History reads `/api/history` and supports deleting one record or clearing all records. The history view uses only server data. Existing localStorage records are left in place and are not merged into the server list. New anonymous predictions continue to use local history; authenticated predictions send the bearer token so the backend can save them to the account.

## Batch history contract gap

The Stage 2 brief names `/api/batches` and `/api/batches/{id}` but does not provide their response fields, and the referenced `docs/API_CONTRACT.md` is absent from this worktree. The frontend does not render batch summaries or detail fields until that schema is available; it does not guess field names.
