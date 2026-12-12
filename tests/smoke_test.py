"""Quick end-to-end checks.   Run:  python -m tests.smoke_test"""
import tempfile
from pathlib import Path

import pandas as pd

from src import config as C
from src import database as db
from src.data_preprocessing import clean
from src.feature_engineering import add_features
from src.predict import predict


def test_cleaning():
    raw = pd.DataFrame([{**{c: 1 for c in C.NUMERIC_RAW}, "gender": "FEMALE", "marital_status": "Single",
                         "education": "Graduate", "employment_type": "Private", "company_type": "MNC",
                         "house_type": "Own", "existing_loans": "No", "emi_scenario": "Vehicle EMI",
                         "monthly_salary": "18000.0.0", "bank_balance": "nan.0", "credit_score": 1200,
                         "monthly_rent": None, "age": "38.0",
                         C.CLF_TARGET: "Eligible", C.REG_TARGET: 900.0}])
    df, _ = clean(raw)
    r = df.iloc[0]
    assert r.gender == "Female" and r.monthly_salary == 18000 and pd.isna(r.bank_balance)
    assert r.credit_score == 850 and r.monthly_rent == 0 and r.age == 38
    print("cleaning OK")


def test_features_and_predict():
    sample = pd.read_parquet(C.APP_SAMPLE).head(200)
    feats = add_features(sample)
    assert {"debt_to_income", "affordability_ratio", "risk_score"} <= set(feats.columns)
    out = predict(sample)
    assert out["predicted_eligibility"].isin(C.CLASS_ORDER).all()
    assert (out["predicted_max_emi"] >= 500).all()
    acc = (out["predicted_eligibility"].values == sample[C.CLF_TARGET].values).mean()
    print(f"prediction OK (accuracy on 200 sample rows: {acc:.1%})")


def test_crud():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "t.db"
        db.init_db(seed_rows=10, db_path=path)
        assert db.count(path) == 10
        rid = db.create({"age": 30, "gender": "Male", C.CLF_TARGET: "Eligible"}, db_path=path)
        assert db.get(rid, path)["age"] == 30
        assert db.update(rid, {"age": 31}, path) and db.get(rid, path)["age"] == 31
        assert len(db.read(filters={C.CLF_TARGET: "Eligible"}, db_path=path)) >= 1
        assert db.delete(rid, path) and db.get(rid, path) is None
    print("CRUD OK")


if __name__ == "__main__":
    test_cleaning()
    test_crud()
    test_features_and_predict()
    print("All smoke tests passed")
