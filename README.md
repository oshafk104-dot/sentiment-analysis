# Sentiment Analysis of Text

An IMDb movie-review sentiment analysis project. The repository contains an offline training and evaluation pipeline that uses text preprocessing, TF-IDF features, and Logistic Regression to classify reviews as positive or negative.

## Features

- Summarize the IMDb dataset and its label distribution.
- Normalize sentiment labels, remove conflicting-label reviews, and deduplicate exact review text during training.
- Clean text while preserving common negations.
- Train a binary Logistic Regression model using TF-IDF unigrams and bigrams.
- Save the fitted vectorizer and model for reuse.
- Evaluate the saved model and write a classification report and confusion matrix.
- Check preprocessing behavior with pytest tests.

The model predicts only `positive` or `negative`. Neutral is not a trained class or implemented threshold result. A Streamlit frontend is being developed separately and is not included in this repository.

## Technology stack

- Python
- pandas
- scikit-learn
- joblib
- Matplotlib
- pytest for the existing preprocessing tests

## Installation

Use Python 3 and create an isolated environment:

```bash
python -m venv .venv
```

Activate it, then install dependencies:

```bash
python -m pip install -r requirements.txt
```

Place the IMDb CSV at `data/raw/IMDB Dataset.csv`. The CSV must contain `review` and `sentiment` columns, with labels `positive` and `negative` (case and surrounding whitespace are normalized by training).

## How to run the model

Run commands from the repository root.

Summarize the dataset:

```bash
python -m src.summarize_data
```

Train the model and write the fitted artifacts plus held-out test data:

```bash
python -m src.train
```

Evaluate the saved model on the held-out data:

```bash
python -m src.evaluate
```

Training creates `models/tfidf_vectorizer.joblib`, `models/logistic_regression.joblib`, and `data/processed/test.csv`. Evaluation writes `reports/evaluation_report.md` and `reports/confusion_matrix.png`. The supplied evaluation report records 90.51% accuracy.

Run the preprocessing unit tests with:

```bash
python -m pytest -q
```

## Streamlit application

The Streamlit application source is not present in this repository, so there is no application command that can currently be run here. Once the separately developed app file is added and its dependencies are declared, launch it from the repository root with:

```bash
python -m streamlit run path/to/app.py
```

Replace `path/to/app.py` with the actual app file path. Streamlit is not included in this repository's `requirements.txt` because no Streamlit source is present here.

## GitHub repository

[oshafk104-dot/sentiment-analysis](https://github.com/oshafk104-dot/sentiment-analysis)

## Documentation

- [Low-Level Design](docs/LLD.md)
- [Testing](docs/TESTING.md)
