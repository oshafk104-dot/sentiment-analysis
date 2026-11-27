# Testing

## Scope and status

This document separates tests present in the repository, test results reported by the project team, and integration tests that remain planned. No tests were run locally for this documentation update.

## Preprocessing tests

`tests/test_preprocess.py` contains seven cases:

| Test | Behavior checked | Result status |
|---|---|---|
| `test_empty_string` | Empty input returns an empty string. | No result reported for the synced revision. |
| `test_only_punctuation` | Punctuation-only input cleans to an empty string. | No result reported for the synced revision. |
| `test_html_removal` | HTML tags are removed and text is lowercased. | No result reported for the synced revision. |
| `test_emojis` | Emoji characters are removed while words remain. | No result reported for the synced revision. |
| `test_negation_preservation` | `isn't` expands to `is not`. | No result reported for the synced revision. |
| `test_url_removal` | A URL is removed while review text remains. | No result reported for the synced revision. |
| `test_non_string_input` | `clean_text(None)` raises `ValueError`. | No result reported for the synced revision. |

The prior workspace attempt to run `python -m pytest -q` could not collect tests because pytest was unavailable (`No module named pytest`). That was not a test pass/fail result. No preprocessing outcome was supplied by Person 1 for the current synced revision.

## Prediction tests

`tests/test_prediction.py` covers 12 pytest cases. **Person 1 reported that all 12 prediction tests passed. This result is recorded as a team-reported result; the tests were not run locally for this documentation update.**

| Test case(s) | Count | Coverage | Reported result |
|---|---:|---|---|
| `test_positive_review` | 1 | Positive output, score above 0.60, and positive confidence equal to score. | Passed (Person 1 report). |
| `test_negative_review` | 1 | Negative output, score below 0.40, and confidence equal to the negative probability. | Passed (Person 1 report). |
| `test_neutral_threshold_handling` with scores 0.40, 0.50, and 0.60 | 3 | Inclusive neutral boundaries and center; score and threshold-derived confidence. | Passed (Person 1 report). |
| `test_empty_or_cleaned_empty_input` | 3 | Empty, whitespace-only, and punctuation-only inputs raise `ValueError`. | Passed (Person 1 report). |
| `test_non_string_input` | 3 | `None`, integer, and list inputs raise `ValueError`. | Passed (Person 1 report). |
| `test_batch_prediction` | 1 | Batch output order, positive and negative predictions, and required output keys. | Passed (Person 1 report). |
| **Total** | **12** | Positive, negative, neutral thresholds, validation, and batch prediction. | **12 passed (Person 1 report).** |

The prediction tests load `src.predict`, which loads the saved model and vectorizer artifacts at import time. The tests use the repository's saved artifacts for the ordinary positive, negative, and batch cases; neutral boundary probabilities are supplied with test doubles.

## Prediction behavior covered

- Positive when `score` (positive-class probability) is greater than 0.60.
- Negative when `score` is less than 0.40.
- Neutral when `score` is between 0.40 and 0.60, inclusive; the model itself has no trained neutral class.
- Validation rejects non-string, blank, and text that becomes empty after cleaning.
- Batch prediction returns one result per input in input order for valid lists of strings.

## Person 2 reported Streamlit integration verification

Person 2 reports that the Streamlit app was integrated with the real `src.predict.predict()` API and verified end to end. Person 2 reported these results:

- 33 tests passed.
- Python compilation passed.
- Real positive, negative, and neutral predictions were verified end to end.
- Streamlit returned HTTP 200.
- The mock implementation was preserved separately.

The exact breakdown of the 33 tests and the command used were not provided. Person 1 had earlier reported 12 prediction tests passed. It is unknown whether Person 2's 33-test result includes those 12 or came from a separate run; the reports are kept separate and are not added together. No tests were run locally for this documentation update.

The reported integration covers the real prediction API and the three output sentiments. The current synced `origin/main` checkout does not contain `app/app.py` or a Streamlit dependency declaration, so the frontend code, its remaining test coverage, and a reproducible local run could not be inspected here. Frontend validation and error-state behavior are therefore not described as tested.
