# Sentiment Analysis of Text

This project trains and evaluates an IMDb movie-review sentiment classifier. The saved Logistic Regression model learns two classes, `positive` and `negative`. A Python prediction API uses the positive-class probability to return positive, negative, or threshold-based neutral output.

## Features

- Clean review text while preserving common negations.
- Remove conflicting-label rows and exact duplicate reviews before training.
- Train a TF-IDF and Logistic Regression model using a stratified train/test split.
- Save the fitted vectorizer and model, then evaluate held-out reviews.
- Predict single reviews or batches through `src.predict`.
- Return `sentiment`, positive-class `score`, and `confidence` for each prediction.

Neutral is not a separately trained class. `src.predict` returns neutral when the positive-class score is between 0.40 and 0.60 inclusive; scores above 0.60 are positive and scores below 0.40 are negative.

## Project structure

```text
data/                         # ignored by Git; provide raw CSV, training writes processed test data
  raw/IMDB Dataset.csv        # required input for summary and training
  processed/test.csv          # held-out data written by training
docs/                         # low-level design and testing documentation
models/                       # saved TF-IDF vectorizer and Logistic Regression model
reports/                      # dataset and model evaluation reports
src/
  evaluate.py                 # held-out evaluation
  predict.py                  # predict(text) and predict_batch(texts)
  preprocess.py               # shared text cleanup
  summarize_data.py           # dataset summary
  train.py                    # training pipeline
tests/
  test_preprocess.py
  test_prediction.py
requirements.txt
```

## Technology

Python, pandas, scikit-learn, joblib, Matplotlib, and pytest.

## Setup

From the repository root, create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
python -m pip install -r requirements.txt
```

Activate `.venv` using the command for your shell. Provide `data/raw/IMDB Dataset.csv` with `review` and `sentiment` columns labeled `positive` or `negative`. The dataset is not included in the repository.

## Run the model

Summarize the input dataset:

```bash
python -m src.summarize_data
```

Train the model and create the saved artifacts and held-out CSV:

```bash
python -m src.train
```

Evaluate the saved model on the held-out CSV:

```bash
python -m src.evaluate
```

Training writes `models/tfidf_vectorizer.joblib`, `models/logistic_regression.joblib`, and `data/processed/test.csv`. Evaluation writes `reports/evaluation_report.md` and `reports/confusion_matrix.png`. The checked-in evaluation report records 90.51% accuracy.

## Prediction API

The saved model and vectorizer must exist before importing `src.predict`; the module loads both artifacts at import time.

```python
from src.predict import predict, predict_batch

single_result = predict("A moving film with excellent performances.")
batch_results = predict_batch([
    "A moving film with excellent performances.",
    "A dull film with terrible performances.",
])
```

Each result is a mapping with:

- `sentiment`: `positive`, `negative`, or threshold-derived `neutral`.
- `score`: the Logistic Regression probability for the positive class.
- `confidence`: selected-class probability for positive/negative; a threshold-derived measure for neutral, not a neutral-class probability.

Both functions raise `ValueError` for invalid input. `predict_batch` accepts a list of strings and preserves their order.

## Tests

Run the repository test suite with:

```bash
python -m pytest -q
```

Person 1 reported **12 prediction tests passed**. Person 2 later reported **33 tests passed**, successful Python compilation, positive/negative/neutral real-model predictions through Streamlit, and an HTTP 200 response. These are separate reports; it is unknown whether the 33-test result includes Person 1's 12. Neither result was produced by a test run for this documentation update. See [TESTING.md](docs/TESTING.md) for details and the unavailable test breakdown.

## Streamlit application

Person 2 reports that the Streamlit app is integrated with the real `src.predict.predict()` API and has been verified end to end. The reported workflow sends review text to `predict(text)` and presents its `sentiment`, `score`, and `confidence` fields. Neutral is threshold-derived from the positive-class score; it is not a separately trained class.

Run the app with the reported command:

```bash
streamlit run app/app.py
```

**Checkout note:** `app/app.py` and a Streamlit dependency declaration are absent from the `origin/main` checkout used for this documentation update. The command cannot be run from this checkout until the app source and its dependencies are added. If Streamlit is not installed, install it separately with `python -m pip install streamlit`.

## Repository

[oshafk104-dot/sentiment-analysis](https://github.com/oshafk104-dot/sentiment-analysis)

## Documentation

- [Low-Level Design](docs/LLD.md)
- [Testing](docs/TESTING.md)

## React + FastAPI application

The React client is in `frontend/`; the FastAPI service calls the existing prediction adapter and saved model. Keep the model artifacts in `models/` present before starting the backend.

### PostgreSQL setup (Windows)

1. Open the official [PostgreSQL Windows download page](https://www.postgresql.org/download/windows/) and choose the interactive EDB installer. Install the PostgreSQL server; pgAdmin is useful for the database commands below. The PostgreSQL page lists the installer and supported Windows versions.
2. In the installer, keep port `5432`, set a password for the `postgres` administrator, and allow the installer to register/start the PostgreSQL Windows service.
3. Open **SQL Shell (psql)** from the Start menu, connect to `localhost` on port `5432` as `postgres`, and enter the administrator password. Create the project role and database:

   ```sql
   CREATE ROLE sentimentai WITH LOGIN PASSWORD 'choose-a-local-password';
   CREATE DATABASE sentimentai OWNER sentimentai;
   ```

   Use a local development password and keep it out of Git. If it contains URL-reserved characters, percent-encode them in `DATABASE_URL`.

### Configure and start the backend

From the repository root, create a local environment file and edit its database password and JWT secret:

```powershell
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Paste the generated value into `JWT_SECRET_KEY` in `.env`. Set `DATABASE_URL` there to `postgresql+psycopg://sentimentai:<your-password>@localhost:5432/sentimentai`. `.env` is ignored by Git.

Install dependencies and apply the Alembic migration:

```bash
python -m pip install -r requirements.txt
python -m alembic upgrade head
```

Start the API:

```bash
python -m uvicorn api.main:app --reload
```

The API does not create or migrate tables automatically. Apply new Alembic migrations before starting a deployment.

In a second terminal, install the frontend dependencies and start Vite:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite (normally `http://127.0.0.1:5173`). Vite forwards `/api` requests to `http://127.0.0.1:8000`. To use another API host, set `SENTIMENTAI_API_URL` before starting Vite. The frontend stores successful review history in the current browser's local storage.

Authentication and database APIs are documented in [API Contract for Person 2](docs/API_CONTRACT.md). Existing single and batch prediction response bodies remain unchanged. Anonymous predictions are supported; prediction history is written only when a valid bearer token is supplied.
