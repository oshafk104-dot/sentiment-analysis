from pathlib import Path
import pandas as pd

DATA_PATH = Path("data/raw/IMDB Dataset.csv")
REPORT_PATH = Path("reports/dataset_summary.md")


def summarize_dataset():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)

    required_columns = {"review", "sentiment"}

    if not required_columns.issubset(df.columns):
        raise ValueError("Dataset must contain review and sentiment columns")

    review_lengths = (
        df["review"].fillna("").astype(str).str.split().str.len()
    )

    report = f"""
# IMDb 50K Dataset Summary

## 1. Dataset Information
- Total rows: {len(df)}
- Total columns: {len(df.columns)}

## 2. Columns and Data Types
{df.dtypes.to_string()}

## 3. Label Values
{df["sentiment"].value_counts().to_string()}

## 4. Missing Values
{df.isnull().sum().to_string()}

## 5. Duplicate Records
- Duplicate rows: {df.duplicated().sum()}
- Duplicate reviews: {df["review"].duplicated().sum()}

## 6. Class Balance (%)
{(df["sentiment"].value_counts(normalize=True) * 100).round(2).to_string()}

## 7. Review Length Statistics (words)
{review_lengths.describe().round(2).to_string()}
"""

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(report, encoding="utf-8")

    print("Dataset analysis completed!")
    print(f"Total reviews: {len(df)}")
    print("Label distribution:")
    print(df["sentiment"].value_counts())
    print(f"Report saved to: {REPORT_PATH}")


if __name__ == "__main__":
    summarize_dataset()
