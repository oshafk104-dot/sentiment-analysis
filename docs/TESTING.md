# Testing

## Purpose

This document records the tests present in the repository, the observed execution status, and a plan for testing the prediction and frontend integration that is still under development. Proposed cases below are plans; they are not completed tests or results.

## Existing preprocessing tests

The test suite is `tests/test_preprocess.py`. It contains these seven pytest cases:

| Test | Expected behavior | Execution result in this environment |
|---|---|---|
| `test_empty_string` | Empty input returns an empty string. | Not run: pytest is not installed. |
| `test_only_punctuation` | Punctuation-only text cleans to an empty string. | Not run: pytest is not installed. |
| `test_html_removal` | HTML tags are removed and text is lowercased. | Not run: pytest is not installed. |
| `test_emojis` | Emoji characters are removed while words remain. | Not run: pytest is not installed. |
| `test_negation_preservation` | `isn't` is expanded to `is not`. | Not run: pytest is not installed. |
| `test_url_removal` | A URL is removed while surrounding review text remains. | Not run: pytest is not installed. |
| `test_non_string_input` | `clean_text(None)` raises `ValueError`. | Not run: pytest is not installed. |

### Actual execution result

The command `python -m pytest -q` was attempted. It exited before collecting or executing tests with `No module named pytest`. Therefore no preprocessing test passed or failed in this environment; the test outcomes are unknown. `pytest` is included in the project requirements so the suite can be run after installing dependencies.

The separate model evaluation result recorded in `reports/evaluation_report.md` is 90.51% accuracy on 9,917 held-out examples. This is a model evaluation result, not a pytest result.

## Existing validation and evaluation checks

The source also includes runtime checks that are not automated tests in the checked-in suite:

- Training rejects labels outside `positive` and `negative`.
- Training rejects a training partition that becomes entirely empty after text cleaning.
- Dataset summarization checks that the CSV exists and contains `review` and `sentiment` columns.
- Evaluation checks that the saved model, vectorizer, and held-out CSV exist before loading them.

No separate integration-test cases or execution results for these checks are recorded in the repository.

## Planned prediction and frontend integration test plan

The Streamlit frontend and a user-facing prediction function are not present in this repository. The following cases are a plan for when those components are integrated; none has been executed.

| Area | Planned case | Expected result |
|---|---|---|
| Input validation | Submit a valid non-empty review string. | Accept the review and pass it to preprocessing. |
| Input validation | Submit empty or whitespace-only input. | Show a clear validation message and do not call the model. |
| Input validation | Submit a non-string value where the interface allows it. | Reject it safely; do not crash the UI. |
| Prediction integration | Load the saved vectorizer and classifier artifacts. | Both artifacts load and are used together for prediction. |
| Prediction integration | Submit text through the frontend prediction path. | Apply `clean_text`, transform with the saved TF-IDF vectorizer, and call the Logistic Regression classifier. |
| Prediction integration | Submit text containing HTML, a URL, or a negated contraction. | Apply the same cleanup behavior used by training and evaluation. |
| Prediction output | Predict a review. | Display the classifier's `positive` or `negative` output. The current model has no neutral output. |
| Error handling | Required model or vectorizer artifact is absent or unreadable. | Show a useful error state rather than an unhandled UI failure. |
| End-to-end smoke test | Run the integrated frontend with valid review text. | Receive and display one binary prediction using the persisted artifacts. |

After implementation, run these tests with the environment's configured test framework, record the command and actual pass/fail counts, and keep planned cases separate from executed results.
