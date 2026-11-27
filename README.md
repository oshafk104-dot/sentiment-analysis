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

Person 1 reported **12 prediction tests passed**. This result is documented as a team report, not a test run performed for this documentation update. See [TESTING.md](docs/TESTING.md) for the test cases and pending frontend integration checks.

## Frontend

No frontend application is included in this repository. A frontend-to-prediction connection remains pending Person 2's verification, so this README does not include a Streamlit launch command or claim that the UI is integrated.

## Repository

[oshafk104-dot/sentiment-analysis](https://github.com/oshafk104-dot/sentiment-analysis)

## Documentation

- [Low-Level Design](docs/LLD.md)
- [Testing](docs/TESTING.md)
