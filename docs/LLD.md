# Low-Level Design: Sentiment Analysis of Text

## 1. Introduction

### Project overview

This project trains a binary sentiment classifier for IMDb movie reviews. The implemented pipeline loads labeled review data, removes conflicting-label and duplicate reviews, cleans text, builds TF-IDF features, trains Logistic Regression, saves the trained artifacts, and evaluates them on a held-out test set. A Streamlit frontend is being developed separately and is not included in the inspected repository.

### Problem statement

Movie reviews are free-form text, so their sentiment cannot be read directly by a computer without transforming the text into features and applying a classification method. The project uses labeled IMDb reviews to learn a model that classifies a review as positive or negative.

### Objectives

- Prepare review text while retaining useful negation words.
- Train a reproducible binary classifier using a stratified train/test split.
- Save the vectorizer and classifier for later use.
- Measure held-out performance and produce a classification report and confusion matrix.

### Scope

The repository covers dataset summarization, model training, text preprocessing, and offline model evaluation. The checked-in test suite covers text preprocessing. There is no implemented user-facing prediction service, Streamlit application, or neutral classification threshold in the inspected source. The classifier's trained labels are `negative` and `positive` only.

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
| `pytest` | Test framework imported by the preprocessing tests. |

Streamlit is not present in the inspected source or dependency declarations; the separately developed frontend's dependency setup is outside this repository snapshot.

## 3. System Architecture

### Overall architecture

The implemented system is an offline training and evaluation pipeline. Training saves two reusable artifacts and a held-out CSV. Evaluation loads those artifacts and the held-out data, applies the same text cleaning and vectorization approach, then writes metrics and a confusion matrix. A separate frontend may consume the saved artifacts in future integration, but its behavior and interface are not defined by this repository.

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
    CSV -. summarized by .-> SUMMARY[Dataset summary utility]
    APP[Separate Streamlit frontend: not in this repository] -. proposed artifact integration .-> ART
```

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

Negation contractions are expanded before punctuation removal.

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

There is no standalone prediction module or public prediction function in the inspected source. The implemented prediction path is inside `src/evaluate.py`: it loads the model and vectorizer, cleans review text, transforms it, and calls `model.predict`. The model returns one of its two trained labels, `negative` or `positive`.

### Frontend module

The Streamlit frontend is being developed separately and is absent from this repository snapshot. The checked-in code does not define frontend screens, input validation behavior for a UI, or an application-to-model interface. The saved model and vectorizer are the available artifacts that a future frontend integration could load.

## 6. Algorithm Design

### TF-IDF

The system represents each cleaned review as a sparse TF-IDF feature vector. It considers one-word and two-word terms, excludes terms appearing in fewer than two training documents, and caps the vocabulary at 50,000 features. Vocabulary and inverse-document-frequency values are learned from training reviews only to avoid fitting the feature extractor on held-out test data. The same saved vectorizer is used during evaluation.

### Logistic Regression

The classifier is scikit-learn's `LogisticRegression` with `max_iter=1000` and random state 42. It is trained on TF-IDF vectors with the two target labels. The implementation uses the estimator's default solver and other default settings.

### Sentiment prediction

For evaluation, a review is cleaned, transformed with the saved vectorizer, then passed to the saved classifier's `predict` method. The output is one of the trained binary labels. There is no separate runtime prediction API in the repository.

### Neutral threshold mechanism

No neutral threshold mechanism is implemented in the inspected source. Training uses only positive and negative labels, and evaluation uses `predict`, not a probability-based threshold rule. Therefore neutral is not a trained class and the current implementation does not emit a neutral result. A neutral policy would require a separately specified probability method and threshold, neither of which is established by the current code or reports.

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

### Prediction sequence: proposed frontend integration

The repository does not contain the Streamlit application or an inference module. This diagram is the requested integration design, not a description of an implemented user flow. It shows the expected path from frontend input to the existing binary classifier; validation and a callable prediction interface must be implemented when the separate frontend is integrated.

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit frontend (planned)
    participant Validate as Input validation (planned)
    participant Clean as src/preprocess.py clean_text
    participant Vectorizer as Saved TF-IDF vectorizer
    participant Model as Saved Logistic Regression

    Note over UI,Model: Proposed flow only; frontend and prediction service are not implemented in this repository.
    User->>UI: Submit review text
    UI->>Validate: Check input is a non-empty string
    alt Invalid or blank input
        Validate-->>UI: Return validation message
        UI-->>User: Ask for a valid review
    else Valid review
        Validate-->>UI: Accept review
        UI->>Clean: Apply shared text cleanup
        Clean-->>UI: Cleaned review string
        UI->>Vectorizer: Transform with saved training vocabulary and IDF
        Vectorizer-->>UI: Sparse TF-IDF feature vector
        UI->>Model: Predict using saved classifier
        Model-->>UI: Positive or negative class
        UI-->>User: Display binary sentiment result
    end
```

## 8. Testing

### Unit testing

`tests/test_preprocess.py` contains seven pytest cases covering empty input, punctuation-only input, HTML tag removal, emoji removal, negation preservation, URL removal, and rejection of non-string input. The suite was not executed because pytest is not installed in the current environment; no case-level result is available. See [TESTING.md](TESTING.md) for the command result and planned integration tests.

### Integration testing

`src/evaluate.py` implements the offline integration path from saved model and vectorizer through held-out CSV loading, preprocessing, feature transformation, prediction, metric generation, and report/image output. No separate integration-test cases or execution results are recorded in the repository.

### Input validation testing

The checked-in unit test checks that `clean_text(None)` raises `ValueError`. Training also contains runtime checks for unexpected labels and for a training partition that becomes entirely empty after cleaning. These are code-level checks; the repository does not record test execution results for them. The evaluation script checks that the model, vectorizer, and test CSV files exist before loading.

### Actual test results

The actual reported model evaluation is **90.51% accuracy** on the held-out test split, as recorded in `reports/evaluation_report.md` (9,917 test reviews; 4,940 negative and 4,977 positive). The report gives macro precision 0.9055, macro recall 0.9051, and macro F1-score 0.9051. Its confusion matrix, ordered as actual/predicted negative then positive, is `[[4397, 543], [398, 4579]]`. These are model evaluation results, not pytest results. The pytest attempt could not collect tests because pytest is unavailable in the current environment.

## 9. Error Handling

- `clean_text` raises `ValueError` for values that are not strings and returns an empty string for blank strings.
- Training raises `ValueError` if labels fall outside `positive` and `negative`, or if all cleaned training reviews are empty.
- Dataset summarization raises `FileNotFoundError` if the input CSV is missing and `ValueError` if required columns are absent.
- Evaluation raises `FileNotFoundError` when any saved model artifact or held-out test CSV is missing. Test review values are filled with empty strings and cast to strings before cleaning.
- CSV parsing, artifact deserialization, and filesystem write failures are not wrapped in custom error handling in the inspected scripts; their underlying exceptions will surface.

## 10. Limitations

- The classifier supports only positive and negative output labels; neutral sentiment is not modeled or emitted.
- The neutral threshold behavior requested as a design topic is not implemented in the available code.
- No end-user prediction service or Streamlit frontend is present in the repository snapshot.
- The dataset is IMDb movie reviews, so performance on other topics, languages, or writing styles is not established by the supplied evaluation.
- TF-IDF with Logistic Regression relies on learned word and phrase patterns and may miss sarcasm, context, and complex mixed opinions; the evaluation report includes possible explanations for some errors, not verified causal analysis.
- The source repository does not declare pinned dependency versions or measured hardware requirements.

## 11. Future Enhancements

- Complete and document the separate Streamlit frontend, including its integration contract with the saved artifacts.
- If a neutral output is required, define and validate a probability-based threshold policy explicitly; keep the model's trained labels binary unless training data and design are deliberately changed.
- Add recorded automated integration tests for artifact loading, the complete prediction path, and report generation.
- Record dependency versions and supported runtime requirements for reproducible setup.
- Evaluate on additional review sources and analyze errors across sarcasm, mixed sentiment, and review length.

## 12. Conclusion

The repository implements a reproducible offline pipeline that cleans IMDb reviews, extracts training-only TF-IDF features, fits a binary Logistic Regression classifier, and evaluates the saved model on held-out data. The supplied evaluation report records 90.51% accuracy. This LLD describes the code and results that are present, while identifying the separately developed frontend and any neutral threshold policy as work not implemented in the inspected repository.
