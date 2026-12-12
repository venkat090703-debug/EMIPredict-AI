"""Step 3 - Feature engineering.

`add_features(df)` derives financial ratios, risk scores and interaction
features from the 22 raw inputs. The SAME function is used during training
and inside the Streamlit app so features are always computed identically.

`build_preprocessor()` returns the sklearn ColumnTransformer that imputes,
scales numeric features and one-hot / ordinal encodes categorical ones.
"""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, OrdinalEncoder, StandardScaler
from sklearn.impute import SimpleImputer

from src import config as C

EDUCATION_ORDER = ["High School", "Graduate", "Post Graduate", "Professional"]
EMPLOYMENT_STABILITY = {"Government": 1.0, "Private": 0.7, "Self-employed": 0.5}
COMPANY_STABILITY = {"MNC": 1.0, "Large Indian": 0.9, "Mid-size": 0.7, "Small": 0.5, "Startup": 0.4}


def _safe_div(a, b):
    b = np.where(np.asarray(b, dtype=float) <= 0, np.nan, b)
    return np.asarray(a, dtype=float) / b


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of df with engineered features added."""
    d = df.copy()
    salary = d["monthly_salary"].astype(float)
    expenses = d[C.EXPENSE_COLS].fillna(0).sum(axis=1)

    # ---- Financial ratios ------------------------------------------------
    d["total_monthly_expenses"] = expenses
    d["total_obligations"] = expenses + d["current_emi_amount"].fillna(0)
    d["disposable_income"] = salary - d["total_obligations"]
    d["debt_to_income"] = _safe_div(d["current_emi_amount"].fillna(0), salary)
    d["expense_to_income"] = _safe_div(expenses, salary)
    d["obligation_to_income"] = _safe_div(d["total_obligations"], salary)
    d["savings_rate"] = _safe_div(d["disposable_income"], salary)

    # Requested EMI (flat, interest-free approximation) and affordability
    d["requested_emi"] = _safe_div(d["requested_amount"], d["requested_tenure"])
    d["requested_emi_to_income"] = _safe_div(d["requested_emi"], salary)
    d["affordability_ratio"] = _safe_div(d["requested_emi"], d["disposable_income"].clip(lower=1))
    d["loan_to_annual_income"] = _safe_div(d["requested_amount"], salary * 12)

    # ---- Liquidity -------------------------------------------------------
    d["liquid_assets"] = d["bank_balance"] + d["emergency_fund"]
    d["bank_balance_to_income"] = _safe_div(d["bank_balance"], salary)
    d["emergency_fund_months"] = _safe_div(d["emergency_fund"], d["total_obligations"].clip(lower=1))
    d["liquidity_to_loan"] = _safe_div(d["liquid_assets"], d["requested_amount"])

    # ---- Risk scoring (credit history + employment stability) -------------
    d["credit_score_norm"] = (d["credit_score"] - 300) / 550
    d["employment_stability"] = (
        d["employment_type"].map(EMPLOYMENT_STABILITY).astype(float).fillna(0.6) * 0.5
        + d["company_type"].map(COMPANY_STABILITY).astype(float).fillna(0.7) * 0.3
        + np.minimum(d["years_of_employment"].fillna(0), 10) / 10 * 0.2
    )
    d["risk_score"] = (                # 0 = safest, 1 = riskiest
        (1 - d["credit_score_norm"].fillna(0.5)) * 0.40
        + d["obligation_to_income"].clip(0, 1.5).fillna(0.7) / 1.5 * 0.30
        + (1 - d["employment_stability"]) * 0.15
        + d["requested_emi_to_income"].clip(0, 1).fillna(0.3) * 0.15
    )
    d["dependents_ratio"] = _safe_div(d["dependents"], d["family_size"])
    d["income_per_member"] = _safe_div(salary, d["family_size"])

    # ---- Interaction features ------------------------------------------
    d["credit_x_disposable"] = d["credit_score_norm"] * d["disposable_income"]
    d["disposable_x_tenure"] = d["disposable_income"] * d["requested_tenure"]
    d["surplus_after_requested_emi"] = d["disposable_income"] - d["requested_emi"]

    return d.replace([np.inf, -np.inf], np.nan)


ENGINEERED_NUMERIC = [
    "total_monthly_expenses", "total_obligations", "disposable_income", "debt_to_income",
    "expense_to_income", "obligation_to_income", "savings_rate", "requested_emi",
    "requested_emi_to_income", "affordability_ratio", "loan_to_annual_income",
    "liquid_assets", "bank_balance_to_income", "emergency_fund_months", "liquidity_to_loan",
    "credit_score_norm", "employment_stability", "risk_score", "dependents_ratio",
    "income_per_member", "credit_x_disposable", "disposable_x_tenure",
    "surplus_after_requested_emi",
]
NUMERIC_FEATURES = C.NUMERIC_RAW + ENGINEERED_NUMERIC
ORDINAL_FEATURES = ["education"]
NOMINAL_FEATURES = [c for c in C.CATEGORICAL_RAW if c not in ORDINAL_FEATURES]


def build_preprocessor(scale: bool = True) -> ColumnTransformer:
    num_steps = [("impute", SimpleImputer(strategy="median"))]
    if scale:
        num_steps.append(("scale", StandardScaler()))
    return ColumnTransformer([
        ("num", Pipeline(num_steps), NUMERIC_FEATURES),
        ("ord", Pipeline([
            ("impute", SimpleImputer(strategy="most_frequent")),
            ("encode", OrdinalEncoder(categories=[EDUCATION_ORDER],
                                      handle_unknown="use_encoded_value", unknown_value=-1)),
        ]), ORDINAL_FEATURES),
        ("nom", Pipeline([
            ("impute", SimpleImputer(strategy="most_frequent")),
            ("encode", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]), NOMINAL_FEATURES),
    ], verbose_feature_names_out=False)


def _to_object(X: pd.DataFrame) -> pd.DataFrame:
    """Pandas 'string' dtype -> object so SimpleImputer handles pd.NA."""
    X = X.copy()
    for col in C.CATEGORICAL_RAW:
        if col in X:
            X[col] = X[col].astype(object).where(X[col].notna(), np.nan)
    return X


def build_feature_pipeline(scale: bool = True) -> Pipeline:
    """raw 22 columns -> engineered + encoded matrix (used as first model steps)."""
    return Pipeline([
        ("clean_types", FunctionTransformer(_to_object)),
        ("engineer", FunctionTransformer(add_features)),
        ("preprocess", build_preprocessor(scale=scale)),
    ])
