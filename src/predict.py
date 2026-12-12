"""Load the champion models and make predictions (used by the Streamlit app)."""
import json
from functools import lru_cache

import joblib
import numpy as np
import pandas as pd

from src import config as C
from src.feature_engineering import add_features


@lru_cache(maxsize=1)
def load_models():
    clf = joblib.load(C.MODELS_DIR / "best_classifier.joblib")
    reg = joblib.load(C.MODELS_DIR / "best_regressor.joblib")
    meta = json.loads((C.MODELS_DIR / "model_metadata.json").read_text(encoding="utf-8"))
    return clf, reg, meta


def _prepare(records: pd.DataFrame) -> pd.DataFrame:
    X = records[C.RAW_FEATURES].copy()
    for col in C.CATEGORICAL_RAW:
        X[col] = X[col].astype(object)
    for col in C.NUMERIC_RAW:
        X[col] = pd.to_numeric(X[col], errors="coerce")
    return X


def predict(records: pd.DataFrame) -> pd.DataFrame:
    """records: DataFrame with the 22 raw input columns. Returns predictions."""
    clf, reg, meta = load_models()
    X = _prepare(records)
    proba = clf.predict_proba(X)
    classes = meta["class_order"]
    out = pd.DataFrame(proba, columns=[f"prob_{c}" for c in classes], index=records.index)
    out["predicted_eligibility"] = [classes[i] for i in proba.argmax(axis=1)]
    out["confidence"] = proba.max(axis=1)
    out["predicted_max_emi"] = np.clip(reg.predict(X), 500, None)   # domain floor INR 500
    return out


def emi_for(amount: float, tenure_months: int, annual_rate: float = 0.12) -> float:
    """Standard amortised EMI formula: P*r*(1+r)^n / ((1+r)^n - 1)."""
    r = annual_rate / 12
    if r == 0:
        return amount / tenure_months
    f = (1 + r) ** tenure_months
    return amount * r * f / (f - 1)


def max_loan_for(emi: float, tenure_months: int, annual_rate: float = 0.12) -> float:
    """Inverse of emi_for: loan amount whose EMI equals `emi`."""
    r = annual_rate / 12
    if r == 0:
        return emi * tenure_months
    f = (1 + r) ** tenure_months
    return emi * (f - 1) / (r * f)


def financial_snapshot(record: pd.DataFrame) -> dict:
    """Key engineered ratios for one applicant (for the app's explanation panel)."""
    d = add_features(_prepare(record)).iloc[0]
    keys = ["total_monthly_expenses", "disposable_income", "debt_to_income", "expense_to_income",
            "requested_emi", "requested_emi_to_income", "emergency_fund_months", "risk_score"]
    return {k: float(d[k]) if pd.notna(d[k]) else None for k in keys}
