# Low-Level Design: Sentiment Analysis of Text

## 1. Introduction

### Project overview

This project trains and evaluates a binary sentiment classifier for IMDb movie reviews, then exposes prediction helpers in `src/predict.py`. The classifier is trained on positive and negative examples. The prediction API derives a neutral label from the positive-class probability using configured thresholds; neutral is not a separately trained class. Person 2 reports that a Streamlit frontend was integrated with the real prediction API and verified end to end. The app source is not present in the `origin/main` checkout used for this documentation update, so its code could not be inspected here.

### Problem statement

Movie reviews are free-form text, so their sentiment cannot be read directly by a computer without transforming the text into features and applying a classification method. The project uses labeled IMDb reviews to learn a model that classifies a review as positive or negative.

### Objectives

- Prepare review text while retaining useful negation words.
- Train a reproducible binary classifier using a stratified train/test split.
- Save the vectorizer and classifier for later use.
- Measure held-out performance and produce a classification report and confusion matrix.

### Scope

The repository includes dataset summarization, model training, text preprocessing, offline evaluation, and Python prediction helpers. The classifier's trained labels remain `negative` and `positive`; `src/predict.py` maps its positive probability to positive, negative, or threshold-derived neutral output. Person 2 reports that the Streamlit frontend calls the real `src.predict.predict()` API and verified positive, negative, and neutral predictions end to end. The app implementation is not present in this synced checkout, so the reported UI integration cannot be reviewed from source here.

## 2. System Requirements

### Hardware requirements

The repository does not specify a hardware minimum or record the hardware used for training. As a practical baseline for local work with the 50,000-review dataset, use a modern computer with at least 8 GB RAM and several GB of free disk space for the dataset, Python environment, and generated artifacts. A GPU is not required by this implementation.

### Software requirements

- Python environment capable of running the project's pandas, scikit-learn, joblib, and Matplotlib code.
- IMDb CSV at `data/raw/IMDB Dataset.csv` for dataset summary and training.
- The repository's relative directory structure, since the scripts use paths relative to the current working directory.
- A test runner with pytest to run the checked-in preprocessing tests.

The repository does not include a dependency lockfile or declare supported package versions, so exact versions cannot be stated from source.

### Libraries and dependencies

| Library | Use in the implementation |
|---|---|
| `pandas` | Read CSV files, normalize labels, manipulate data, and write held-out test data. |
| `scikit-learn` | Stratified splitting, TF-IDF vectorization, Logistic Regression, and evaluation metrics. |
| `joblib` | Save and load the vectorizer and classifier artifacts. |
| `matplotlib` | Render the confusion matrix image. |
| Python standard library (`pathlib`, `re`, `html`) | File paths, text regular expressions, and HTML entity decoding. |
| `pytest` | Test framework imported by preprocessing and prediction tests. |

`requirements.txt` does not include Streamlit. Person 2 reports using Streamlit for the integrated frontend, but the app source and its dependency declarations are not present in this synced checkout.

## 3. System Architecture

### Overall architecture

The implemented system has offline model training, offline evaluation, and Python inference through `src/predict.py`. Training saves the vectorizer and classifier and a held-out CSV. Evaluation loads those artifacts and writes metrics and a confusion matrix. The inference module loads the saved artifacts at import time and provides single-text and batch prediction functions. Person 2 reports a Streamlit app calling the real `predict(text)` API and verifying all three returned sentiments. The app source is missing from the synced checkout, so only the reported workflow can be documented here.

### Architecture diagram

```mermaid
flowchart LR
    subgraph Training[Implemented training pipeline]
        CSV[IMDb CSV: review and sentiment] --> LOAD[Read CSV and validate labels]
        LOAD --> DEDUP[Remove conflicting-label reviews]
        DEDUP --> UNIQUE[Remove exact duplicate reviews]
        UNIQUE --> SPLIT[Stratified 80/20 split]
        SPLIT --> PREP[clean_text on both partitions]
        PREP --> FIT[Fit TF-IDF on training partition only]
        FIT --> VECT[Transform train and test partitions]
        VECT --> TRAIN[Fit Logistic Regression]
        TRAIN --> ART[Save vectorizer and classifier]
        SPLIT --> TESTCSV[Save held-out raw test.csv]
    end
    subgraph Evaluation[Implemented offline evaluation]
        ART --> EVAL[Load artifacts]
        TESTCSV --> EVAL
        EVAL --> CLEAN[Clean and transform test reviews]
        CLEAN --> PRED[Predict binary sentiment]
        PRED --> REPORT[Write metrics and confusion matrix]
    end
    subgraph Inference[Implemented Python prediction API]
        ART --> LOADAPI[Load artifacts when src.predict is imported]
        CALLER[Python caller] --> API[predict or predict_batch]
        API --> VALID[Validate non-empty text]
        VALID --> CLEANAPI[clean_text]
        CLEANAPI --> TRANSFORM[Saved vectorizer transform]
        LOADAPI --> TRANSFORM
        TRANSFORM --> PROBA[Logistic Regression predict_proba]
        PROBA --> THRESHOLD[Apply 0.40 and 0.60 thresholds]
        THRESHOLD --> RESULT[Return sentiment, score, confidence]
    end
    CSV -. summarized by .-> SUMMARY[Dataset summary utility]
    APP[Streamlit frontend: verified by Person 2 report] --> API
```

The Streamlit-to-API connection and end-to-end positive, negative, and neutral outputs are reported by Person 2. `app/app.py` was not present in the `origin/main` checkout inspected for this update, so the UI implementation itself is not represented by checked-in source in this revision.

### Data flow

1. `src/train.py` reads `data/raw/IMDB Dataset.csv` and expects `review` and `sentiment` columns.
2. It strips whitespace from sentiment labels, lowercases them, and rejects labels outside `positive` and `negative`.
3. It removes every row whose exact review text occurs with conflicting sentiment labels, then removes exact duplicate review strings, keeping the first remaining row.
4. It makes an 80/20 stratified split using random state 42. Text cleaning is applied after splitting.
5. A `TfidfVectorizer` is fitted on training text only. The fitted vectorizer transforms test text, and Logistic Regression is fitted on the training features.
6. Training writes `models/tfidf_vectorizer.joblib`, `models/logistic_regression.joblib`, and `data/processed/test.csv`.
7. `src/evaluate.py` reloads the saved artifacts and test data, cleans test reviews, transforms them, predicts labels, and writes `reports/evaluation_report.md` and `reports/confusion_matrix.png`.

## 4. Dataset Design

### IMDb dataset description

The accompanying `reports/dataset_summary.md` describes an IMDb dataset with 50,000 rows and two columns. It reports 25,000 positive and 25,000 negative labels, no missing values, and 418 duplicate review records. The raw CSV is ignored by Git and was not present in the repository listing inspected for this document; training expects it at `data/raw/IMDB Dataset.csv`.

### Dataset attributes

| Attribute | Type in summary | Meaning and use |
|---|---|---|
| `review` | String | Movie-review text used as model input. |
| `sentiment` | String | Binary target label; accepted values are normalized to `positive` and `negative`. |

The dataset summary reports an average review length of 231.16 words, with a minimum of 4 and maximum of 2,470 words.

### Dataset preprocessing

Training strips whitespace from sentiment labels and lowercases them, rejects labels other than `positive` and `negative`, removes all rows for exact review text associated with conflicting labels, then drops exact duplicate reviews while keeping the first remaining row. It performs a stratified 80/20 split with random state 42 before cleaning text. `clean_text` decodes HTML entities, lowercases, removes URLs and HTML tags, expands a defined set of common contractions (preserving negations), replaces non-letter characters with spaces, and collapses whitespace. Non-string input raises `ValueError`; blank input cleans to an empty string. The vectorizer is fitted on cleaned training text only.

## 5. Module Design

### Data loading module

`src/train.py` loads the raw CSV using `pandas.read_csv`. It normalizes and validates the `sentiment` column, performs conflict filtering and exact-review deduplication, and divides the data into stratified training and test partitions. `src/summarize_data.py` is a separate utility that checks for the `review` and `sentiment` columns and writes dataset statistics to `reports/dataset_summary.md`.

### Text preprocessing module

`src/preprocess.py` defines `clean_text(text: str) -> str`. This is the shared cleanup function used by training and evaluation. It preserves negation meaning by expanding listed contractions before replacing punctuation and other non-letter characters. An input that is not a string raises `ValueError`.

### Feature extraction module

There is no separate feature-extraction file. `src/train.py` configures `TfidfVectorizer` with unigrams and bigrams (`ngram_range=(1, 2)`), at most 50,000 features, and `min_df=2`. The vectorizer is fitted only on cleaned training data, then used to transform test data. Its fitted state is saved as `models/tfidf_vectorizer.joblib`.

### Model training module

`src/train.py` trains `LogisticRegression(max_iter=1000, random_state=42)` using the TF-IDF training matrix and normalized binary labels. It saves the model to `models/logistic_regression.joblib`. It also writes the raw held-out reviews and labels to `data/processed/test.csv` for the evaluation script.

### Prediction module

`src/predict.py` exposes `predict(text)` and `predict_batch(texts)`. On module import, it loads `models/logistic_regression.joblib` and `models/tfidf_vectorizer.joblib` from paths relative to the repository. `predict` requires a non-empty string, applies `clean_text`, raises `ValueError` if validation fails or cleaning leaves no text, transforms the cleaned review with the saved vectorizer, and reads positive and negative probabilities from `predict_proba`. It returns a mapping with `sentiment`, `score`, and `confidence`. `score` is the positive-class probability. `predict_batch` accepts a list of strings, calls the same single-text logic for each item, and preserves input order; a non-list argument raises `ValueError`.

### Frontend module

Person 2 reports that the Streamlit app integrates with the real `src.predict.predict()` function, verifies positive, negative, and neutral predictions end to end, and received HTTP 200 from Streamlit. The intended workflow is: the UI collects review text, calls `predict(text)`, receives `sentiment`, `score`, and `confidence`, and presents the result. Person 2 also reports preserving the mock implementation separately. These UI and runtime results are team-reported; `app/app.py` is absent from the synced `main` checkout, so the frontend code and its precise UI behavior cannot be inspected in this repository revision. The prediction module loads model artifacts when imported, so those files must be available first.

## 6. Algorithm Design

### TF-IDF

The system represents each cleaned review as a sparse TF-IDF feature vector. It considers one-word and two-word terms, excludes terms appearing in fewer than two training documents, and caps the vocabulary at 50,000 features. Vocabulary and inverse-document-frequency values are learned from training reviews only to avoid fitting the feature extractor on held-out test data. The same saved vectorizer is used during evaluation.

### Logistic Regression

The classifier is scikit-learn's `LogisticRegression` with `max_iter=1000` and random state 42. It is trained on TF-IDF vectors with the two target labels. The implementation uses the estimator's default solver and other default settings.

### Sentiment prediction

For API inference, `predict(text)` validates that the input is a non-empty string, cleans it, rejects text that becomes empty, transforms it with the saved TF-IDF vectorizer, and obtains class probabilities from Logistic Regression. The `score` field is the probability for the `positive` class. The trained classifier itself only distinguishes positive and negative; the API applies the following policy to its positive probability:

| Positive probability (`score`) | API `sentiment` |
|---|---|
| Greater than 0.60 | `positive` |
| From 0.40 through 0.60, inclusive | `neutral` |
| Less than 0.40 | `negative` |

The returned `confidence` is the probability of the selected class for positive and negative predictions. For neutral predictions, it is threshold-derived as `1 - 2 * abs(score - 0.5)`. It is not the probability of a neutral model class, because no such class was trained. At scores 0.40 and 0.60 the API returns neutral, as it does throughout the inclusive interval.

`predict_batch(texts)` applies this same behavior to each list entry in order and returns a list of prediction mappings. If an entry is invalid, the corresponding `predict` call raises `ValueError` and the batch call stops with that exception.

### Neutral threshold mechanism

Neutral is not a trained class. The API uses the saved binary model's positive probability to produce neutral when the score is between 0.40 and 0.60 inclusive. Scores greater than 0.60 map to positive; scores below 0.40 map to negative. The `confidence` value for a neutral result is a derived distance-based measure, not a neutral-class probability.

## 7. Sequence Diagrams

### Model training sequence

```mermaid
sequenceDiagram
    actor Operator
    participant Train as src/train.py
    participant CSV as IMDb CSV
    participant Clean as clean_text
    participant Vectorizer as TfidfVectorizer
    participant Classifier as LogisticRegression
    participant Files as Output files

    Operator->>Train: Run python -m src.train
    Train->>CSV: Read review and sentiment columns
    CSV-->>Train: Labeled reviews
    Train->>Train: Strip whitespace and lowercase labels
    Train->>Train: Reject labels outside positive and negative
    alt Unexpected label found
        Train-->>Operator: Raise ValueError
    else Valid binary labels
        Train->>Train: Remove all rows for conflicting-label review text
        Train->>Train: Drop exact duplicate review text, keeping first
        Train->>Train: Stratified split (80/20, random_state=42)
        Train->>Clean: Clean training reviews
        Clean-->>Train: Cleaned training strings
        Train->>Clean: Clean held-out reviews
        Clean-->>Train: Cleaned test strings
        Train->>Train: Reject all-empty cleaned training partition
        Train->>Vectorizer: Fit training text (1-2 grams, max 50000, min_df=2)
        Vectorizer-->>Train: Training sparse matrix and learned vocabulary
        Train->>Vectorizer: Transform held-out text
        Vectorizer-->>Train: Held-out sparse matrix
        Train->>Classifier: Fit training matrix and labels (max_iter=1000)
        Classifier-->>Train: Fitted binary classifier
        Train->>Files: Save vectorizer and classifier joblib files
        Train->>Files: Save held-out raw reviews and labels as test.csv
        Train-->>Operator: Training completed
    end
```

### Prediction and Streamlit workflow

The API flow is implemented in `src/predict.py`. The Streamlit integration and real-model end-to-end predictions are reported as verified by Person 2. The frontend source is absent from this synced checkout, so the diagram records the reported workflow without claiming that the UI source was inspected here.

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit frontend (Person 2 reported)
    participant API as src/predict.py
    participant Clean as clean_text
    participant Vectorizer as Saved TF-IDF vectorizer
    participant Model as Saved Logistic Regression

    Note over User,UI: Person 2 reports real-model integration and HTTP 200; app source is absent from this synced checkout.
    User->>UI: Enter review text
    UI->>API: Proposed call: predict(text)
    API->>API: Validate non-empty string
    alt Invalid or blank input
        API-->>UI: Raise ValueError
        API-->>UI: Raise ValueError; UI handling not inspected
    else Valid input
        API->>Clean: Apply clean_text
        Clean-->>API: Cleaned review
        alt Text empty after cleaning
            API-->>UI: Raise ValueError
        else Cleaned text available
            API->>Vectorizer: Transform review
            Vectorizer-->>API: TF-IDF feature vector
            API->>Model: predict_proba(features)
            Model-->>API: Positive and negative probabilities
            API->>API: Apply positive-score thresholds
            API-->>UI: {sentiment, score, confidence}
            UI-->>User: Display sentiment, score, and confidence
        end
    end
```

For batch use, `predict_batch(texts)` applies the same validation and inference path to each item in list order and returns one mapping per item.

## 8. Testing

### Unit testing

`tests/test_preprocess.py` contains seven pytest cases covering empty input, punctuation-only input, HTML tag removal, emoji removal, negation preservation, URL removal, and rejection of non-string input. The prediction suite and reported result are documented in [TESTING.md](TESTING.md); its 12 passing cases were reported by Person 1 and were not run on this laptop.

### Integration testing

`src/evaluate.py` implements the offline evaluation path from saved model and vectorizer through held-out CSV loading, preprocessing, feature transformation, prediction, metric generation, and report/image output. Person 2 reports successful real-model Streamlit integration, positive/negative/neutral end-to-end predictions, and an HTTP 200 response. The report gives 33 passing tests and successful Python compilation; the test breakdown is unavailable. These are Person 2's reported results and were not run locally for this documentation update. The frontend source is not in the synced checkout.

### Input validation testing

The checked-in unit test checks that `clean_text(None)` raises `ValueError`. Training also contains runtime checks for unexpected labels and for a training partition that becomes entirely empty after cleaning. These are code-level checks; the repository does not record test execution results for them. The evaluation script checks that the model, vectorizer, and test CSV files exist before loading.

### Actual test results

The model evaluation is **90.51% accuracy** on the held-out test split, as recorded in `reports/evaluation_report.md` (9,917 test reviews; 4,940 negative and 4,977 positive). The report gives macro precision 0.9055, macro recall 0.9051, and macro F1-score 0.9051. Its confusion matrix, ordered as actual/predicted negative then positive, is `[[4397, 543], [398, 4579]]`.

Person 1 previously reported 12 prediction tests passed. Person 2 later reported 33 tests passed, successful Python compilation, real-model positive, negative, and neutral predictions through Streamlit, and an HTTP 200 response. The exact breakdown of Person 2's 33 tests and whether they include Person 1's 12 is unavailable, so these results are listed separately and not combined. These results were not run locally for this documentation update. The preprocessing suite has no result reported for this synced revision.

## 9. Error Handling

- `clean_text` raises `ValueError` for values that are not strings and returns an empty string for blank strings.
- `predict` raises `ValueError` for non-string, blank, or cleaned-empty input. It raises `RuntimeError` if the loaded model does not expose both expected labels. Artifact loading errors surface when `src.predict` is imported.
- `predict_batch` raises `ValueError` when its argument is not a list; invalid entries raise through the per-item `predict` call.
- Training raises `ValueError` if labels fall outside `positive` and `negative`, or if all cleaned training reviews are empty.
- Dataset summarization raises `FileNotFoundError` if the input CSV is missing and `ValueError` if required columns are absent.
- Evaluation raises `FileNotFoundError` when any saved model artifact or held-out test CSV is missing. Test review values are filled with empty strings and cast to strings before cleaning.
- CSV parsing, artifact deserialization, and filesystem write failures are not wrapped in custom error handling in the inspected scripts; their underlying exceptions will surface.

## 10. Limitations

- The classifier is trained only on positive and negative classes. Neutral output is derived from a probability threshold, not learned from neutral examples.
- Person 2 reports the frontend integration as verified, but `app/app.py` and Streamlit dependency declarations are absent from the synced `main` checkout, limiting source review and reproducibility from this revision.
- The dataset is IMDb movie reviews, so performance on other topics, languages, or writing styles is not established by the supplied evaluation.
- TF-IDF with Logistic Regression relies on learned word and phrase patterns and may miss sarcasm, context, and complex mixed opinions; the evaluation report includes possible explanations for some errors, not verified causal analysis.
- The source repository does not declare pinned dependency versions or measured hardware requirements.

## 11. Future Enhancements

- Add the Person 2-verified Streamlit app source and its dependency declaration to `main` so the reported integration can be reproduced from this repository.
- Add automated integration tests for the frontend call path, artifact loading failures, and report generation.
- Record dependency versions and supported runtime requirements for reproducible setup.
- Evaluate on additional review sources and analyze errors across sarcasm, mixed sentiment, and review length.

## 12. Conclusion

The repository implements a reproducible IMDb review training and evaluation pipeline and a Python prediction API. The classifier learns positive and negative labels; the API adds a neutral result using the documented positive-probability thresholds and returns sentiment, score, and confidence. The supplied evaluation report records 90.51% accuracy. Person 2 reports successful real-model Streamlit integration and end-to-end verification, but the app source is absent from this synced checkout.
