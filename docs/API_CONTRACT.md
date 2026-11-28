# SentimentAI API contract for Person 2

Base URL in local development: `http://127.0.0.1:8000`

All request bodies are JSON. Responses use JSON unless the status is `204`. Passwords are sent only to registration/login; password hashes are never returned.

## Authentication

### Register

`POST /api/auth/register`

```json
{
  "name": "Sam Example",
  "email": "sam@example.com",
  "password": "a-password-with-8-or-more-characters"
}
```

Returns `201 Created`:

```json
{
  "id": 12,
  "name": "Sam Example",
  "email": "sam@example.com",
  "created_at": "2026-11-28T10:00:00Z"
}
```

Email is validated and normalized to lowercase. Name must contain non-space text and be at most 100 characters. Password length must be 8–128 characters. Duplicate email returns `409`.

### Login

`POST /api/auth/login`

```json
{
  "email": "sam@example.com",
  "password": "a-password-with-8-or-more-characters"
}
```

Returns `200 OK`:

```json
{
  "access_token": "<signed JWT>",
  "token_type": "bearer",
  "expires_in": 1800
}
```

The default token lifetime is 30 minutes. For private endpoints, send:

```http
Authorization: Bearer <access_token>
```

The user ID comes from the verified token. Do not send a `user_id` field.

Wrong email/password returns `401` with `{"detail":"Invalid email or password."}`.

### Current user

`GET /api/auth/me` requires a bearer token and returns the same public user fields as registration. Missing, expired, malformed, or invalid tokens return `401`.

### Logout

`POST /api/auth/logout` requires a bearer token and returns `200`:

```json
{"message":"Logged out. Discard the access token on this device."}
```

Tokens are stateless and are **not revoked on the server**. The frontend must delete its stored token on logout; a copied token remains valid until it expires.

## Predictions

Predictions remain available without login. A valid bearer token causes the same result to be saved to that account’s history. If an `Authorization` header is supplied but invalid, the API returns `401`.

### Single prediction

`POST /api/predict`

```json
{"text":"A moving film with excellent performances."}
```

Response stays compatible with the current frontend:

```json
{"sentiment":"positive","score":0.91,"confidence":0.91}
```

### Batch prediction

`POST /api/predict/batch` accepts 1–20 reviews:

```json
{"texts":["A moving film.","A dull film."]}
```

Response shape stays unchanged:

```json
{
  "results": [
    {"sentiment":"positive","score":0.88,"confidence":0.88},
    {"sentiment":"negative","score":0.12,"confidence":0.88}
  ]
}
```

Authenticated batches create a batch record and one linked analysis per review. The API still returns results in input order.

`score` is the model’s positive-class probability. `confidence` retains the existing model behavior; for a neutral result it is threshold-derived, not a probability from a trained neutral class.

## Private history and batch endpoints

Every endpoint in this section requires `Authorization: Bearer <access_token>`. Every database query is scoped to the token’s user. A missing record and a record owned by someone else both return `404`.

### List history

`GET /api/history` returns the current user’s analyses, newest first:

```json
[
  {
    "id": 41,
    "batch_id": null,
    "review_text": "A moving film.",
    "sentiment": "positive",
    "confidence": 0.91,
    "positive_score": 0.91,
    "negative_score": 0.09,
    "created_at": "2026-11-28T10:04:00Z"
  }
]
```

`GET /api/history/{id}` returns one analysis with the same fields.

`DELETE /api/history/{id}` deletes one of the current user’s analyses and returns `204 No Content`. If the ID is absent or belongs to another user it returns `404`.

`DELETE /api/history` deletes the current user’s analyses and batch records and returns `204 No Content`.

### List and inspect batches

`GET /api/batches` returns the current user’s batch summaries:

```json
[
  {
    "id": 7,
    "total_reviews": 2,
    "positive_count": 1,
    "negative_count": 1,
    "neutral_count": 0,
    "created_at": "2026-11-28T10:05:00Z"
  }
]
```

`GET /api/batches/{id}` returns the same summary plus `results`, an array of linked analysis objects using the history fields above. If an individual linked analysis was deleted, the original batch counts remain as the summary of the completed batch, and that deleted result is absent from `results`.

## Common errors

| Status | Meaning |
| --- | --- |
| `401` | Missing/invalid/expired bearer token on a private endpoint, or incorrect login credentials. |
| `404` | History or batch ID does not exist for the signed-in user. |
| `409` | Registration email is already in use. |
| `422` | Invalid JSON fields, invalid email/password length, invalid review text, or batch size outside 1–20. |
| `503` | Model unavailable, history could not be saved, or `JWT_SECRET_KEY` is not configured. |

FastAPI validation errors use its standard `{"detail":[...]}` format. Other errors use `{"detail":"..."}`.
