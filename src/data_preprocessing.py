"""Step 1 - Data loading, quality assessment, cleaning and train/val/test split.

Run:  python -m src.data_preprocessing
Outputs:
    data/processed/train.parquet, val.parquet, test.parquet
    data/processed/app_sample.parquet       (small sample for the Streamlit app)
    reports/data_quality_report.json / .md
"""
import json

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from src import config as C


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------
def load_raw(path=C.RAW_DATA) -> pd.DataFrame:
    # low_memory=False -> pandas reads whole columns before guessing dtypes
    return pd.read_csv(path, low_memory=False)


# ---------------------------------------------------------------------------
# Quality assessment
# ---------------------------------------------------------------------------
def _to_number(series: pd.Series) -> pd.Series:
    """'18000.0.0' -> 18000.0 ; 'nan.0' -> NaN ; '38' -> 38.0"""
    s = series.astype("string").str.strip().str.replace(r"(\.0)+$", "", regex=True)
    return pd.to_numeric(s, errors="coerce")


def assess_quality(df: pd.DataFrame) -> dict:
    """Collect data quality facts BEFORE cleaning (used in the report)."""
    report = {
        "rows": int(len(df)),
        "columns": int(df.shape[1]),
        "missing_values": {c: int(v) for c, v in df.isna().sum().items() if v > 0},
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "numeric_columns_stored_as_text": {},
        "category_variants": {},
        "out_of_range": {},
    }
    for col in C.NUMERIC_RAW:
        if df[col].dtype == object or str(df[col].dtype).startswith("str"):
            raw = df[col].dropna().astype(str)
            bad = raw[pd.to_numeric(raw, errors="coerce").isna()]
            report["numeric_columns_stored_as_text"][col] = {
                "malformed_values": int(len(bad)),
                "examples": bad.unique()[:5].tolist(),
            }
    for col in C.CATEGORICAL_RAW:
        report["category_variants"][col] = df[col].value_counts(dropna=False).to_dict()

    cs = _to_number(df["credit_score"])
    sal = _to_number(df["monthly_salary"])
    report["out_of_range"] = {
        "credit_score_below_300": int((cs < 300).sum()),
        "credit_score_above_850": int((cs > 850).sum()),
        "monthly_salary_below_15k": int((sal < 15_000).sum()),
        "monthly_salary_above_200k": int((sal > 200_000).sum()),
        "max_monthly_emi_above_50k": int((df[C.REG_TARGET] > 50_000).sum()),
    }
    return report


# ---------------------------------------------------------------------------
# Cleaning
# ---------------------------------------------------------------------------
GENDER_MAP = {"male": "Male", "m": "Male", "female": "Female", "f": "Female"}


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = df.copy()
    log = {}

    # 1. Fix numeric columns that were stored as text ('18000.0.0', 'nan.0')
    for col in C.NUMERIC_RAW + [C.REG_TARGET]:
        before = df[col].isna().sum()
        df[col] = _to_number(df[col])
        log[f"{col}_unparseable_to_nan"] = int(df[col].isna().sum() - before)

    # 2. Standardise categorical spellings
    df["gender"] = df["gender"].astype("string").str.strip().str.lower().map(GENDER_MAP)
    for col in C.CATEGORICAL_RAW:
        df[col] = df[col].astype("string").str.strip()
        invalid = ~df[col].isin(C.CATEGORY_VALUES[col]) & df[col].notna()
        log[f"{col}_invalid_set_nan"] = int(invalid.sum())
        df.loc[invalid, col] = pd.NA
    df[C.CLF_TARGET] = df[C.CLF_TARGET].astype("string").str.strip()

    # 3. Domain rule: people who do not rent pay no rent
    no_rent = df["monthly_rent"].isna() & df["house_type"].isin(["Own", "Family"])
    df.loc[no_rent, "monthly_rent"] = 0.0
    log["monthly_rent_filled_zero_non_renters"] = int(no_rent.sum())

    # 4. Credit score must be within 300-850 (bureau scale) -> clip
    lo, hi = C.CREDIT_SCORE_RANGE
    log["credit_score_clipped"] = int(((df["credit_score"] < lo) | (df["credit_score"] > hi)).sum())
    df["credit_score"] = df["credit_score"].clip(lo, hi)

    # 5. Age stored as float -> integer years
    df["age"] = df["age"].round()

    # 6. Negative money values are impossible
    money = C.EXPENSE_COLS + ["monthly_salary", "current_emi_amount", "bank_balance", "emergency_fund"]
    neg = (df[money] < 0).sum().sum()
    df[money] = df[money].clip(lower=0)
    log["negative_money_values_clipped"] = int(neg)

    # 7. Rows without targets are useless for training
    n = len(df)
    df = df.dropna(subset=[C.CLF_TARGET, C.REG_TARGET])
    log["rows_dropped_missing_target"] = int(n - len(df))

    # 8. Duplicates
    n = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    log["duplicate_rows_dropped"] = int(n - len(df))

    # Remaining missing values (education, rent of renters, credit_score,
    # bank_balance, emergency_fund, ...) are imputed INSIDE the model
    # pipeline using training statistics only -> no data leakage.
    log["remaining_missing"] = {c: int(v) for c, v in df.isna().sum().items() if v > 0}
    log["final_rows"] = int(len(df))
    return df, log


def validate(df: pd.DataFrame) -> list[str]:
    """Simple assertions. Returns list of failed checks (empty = OK)."""
    fails = []
    if not df[C.CLF_TARGET].isin(C.CLASS_ORDER).all():
        fails.append("unknown eligibility labels")
    if (df[C.REG_TARGET] <= 0).any():
        fails.append("non-positive max_monthly_emi")
    if df["credit_score"].dropna().between(*C.CREDIT_SCORE_RANGE).mean() < 1:
        fails.append("credit_score out of range")
    if not df["age"].dropna().between(18, 75).all():
        fails.append("age out of range")
    if df.duplicated().any():
        fails.append("duplicates remain")
    return fails


# ---------------------------------------------------------------------------
# Split
# ---------------------------------------------------------------------------
def split(df: pd.DataFrame):
    """70% train / 15% validation / 15% test, stratified on eligibility."""
    train, temp = train_test_split(
        df, test_size=0.30, stratify=df[C.CLF_TARGET], random_state=C.RANDOM_STATE)
    val, test = train_test_split(
        temp, test_size=0.50, stratify=temp[C.CLF_TARGET], random_state=C.RANDOM_STATE)
    return train.reset_index(drop=True), val.reset_index(drop=True), test.reset_index(drop=True)


def make_app_sample(df: pd.DataFrame, n: int = 20_000) -> pd.DataFrame:
    """Stratified sample (same class mix as the full data) shipped with the app."""
    return (df.groupby(C.CLF_TARGET, group_keys=False)
              .sample(frac=n / len(df), random_state=C.RANDOM_STATE)
              .sample(frac=1, random_state=C.RANDOM_STATE)      # shuffle: rows are grouped by class otherwise
              .reset_index(drop=True))


def _write_markdown(report: dict, log: dict, fails: list, sizes: dict):
    lines = ["# Data Quality Report", "",
             f"Raw rows: **{report['rows']:,}**, columns: **{report['columns']}**", "",
             "## Missing values (raw)", "", "| Column | Missing |", "|---|---|"]
    lines += [f"| {k} | {v:,} |" for k, v in report["missing_values"].items()]
    lines += ["", "## Numeric columns stored as text", "", "| Column | Malformed | Examples |", "|---|---|---|"]
    lines += [f"| {k} | {v['malformed_values']:,} | {', '.join(map(str, v['examples']))} |"
              for k, v in report["numeric_columns_stored_as_text"].items()]
    lines += ["", "## Gender spelling variants", ""]
    lines += [f"- `{k}`: {v:,}" for k, v in report["category_variants"]["gender"].items()]
    lines += ["", "## Out-of-range values", ""]
    lines += [f"- {k}: {v:,}" for k, v in report["out_of_range"].items()]
    lines += ["", "## Cleaning actions", ""]
    lines += [f"- {k}: {v}" for k, v in log.items()]
    lines += ["", "## Validation checks", "", "All passed" if not fails else "\n".join(f"- FAILED: {f}" for f in fails)]
    lines += ["", "## Split sizes", ""] + [f"- {k}: {v:,}" for k, v in sizes.items()]
    (C.REPORTS_DIR / "data_quality_report.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    C.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    C.REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading raw data ...")
    raw = load_raw()
    print(f"  {raw.shape[0]:,} rows x {raw.shape[1]} cols")

    print("Assessing quality ...")
    report = assess_quality(raw)

    print("Cleaning ...")
    df, log = clean(raw)
    fails = validate(df)
    print("  validation:", "OK" if not fails else fails)

    print("Splitting 70/15/15 ...")
    train, val, test = split(df)
    for name, part in [("train", train), ("val", val), ("test", test)]:
        part.to_parquet(C.PROCESSED_DIR / f"{name}.parquet", index=False)
    df.to_parquet(C.PROCESSED_DIR / "clean_full.parquet", index=False)

    # small stratified sample that ships with the Streamlit app (cloud friendly)
    sample = make_app_sample(df)
    sample.to_parquet(C.APP_SAMPLE, index=False)

    sizes = {"clean_rows": len(df), "train": len(train), "validation": len(val),
             "test": len(test), "app_sample": len(sample)}
    (C.REPORTS_DIR / "data_quality_report.json").write_text(
        json.dumps({"raw_assessment": report, "cleaning_log": log,
                    "validation_failures": fails, "split_sizes": sizes}, indent=2, default=str),
        encoding="utf-8")
    _write_markdown(report, log, fails, sizes)
    print("Done:", sizes)


if __name__ == "__main__":
    main()
