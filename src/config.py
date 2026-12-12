"""Central configuration: paths, column groups and constants used everywhere."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data"
RAW_DATA = DATA_DIR / "emi_prediction_dataset.csv"
PROCESSED_DIR = DATA_DIR / "processed"
APP_SAMPLE = PROCESSED_DIR / "app_sample.parquet"   # small sample shipped with the app
DB_PATH = DATA_DIR / "emi_records.db"                # SQLite db used by the CRUD page

MODELS_DIR = ROOT / "models"
REPORTS_DIR = ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

MLFLOW_TRACKING_URI = f"sqlite:///{(ROOT / 'mlflow.db').as_posix()}"
MLFLOW_ARTIFACT_ROOT = (ROOT / "mlruns").as_uri()
CLF_EXPERIMENT = "EMI_Eligibility_Classification"
REG_EXPERIMENT = "EMI_Max_Amount_Regression"
CLF_REGISTERED_NAME = "EMI_Eligibility_Classifier"
REG_REGISTERED_NAME = "EMI_Max_EMI_Regressor"

RANDOM_STATE = 42

# ---- Targets -------------------------------------------------------------
CLF_TARGET = "emi_eligibility"
REG_TARGET = "max_monthly_emi"
CLASS_ORDER = ["Eligible", "High_Risk", "Not_Eligible"]

# ---- The 22 raw input features ---------------------------------------
CATEGORICAL_RAW = [
    "gender", "marital_status", "education", "employment_type",
    "company_type", "house_type", "existing_loans", "emi_scenario",
]
NUMERIC_RAW = [
    "age", "monthly_salary", "years_of_employment", "monthly_rent",
    "family_size", "dependents", "school_fees", "college_fees",
    "travel_expenses", "groceries_utilities", "other_monthly_expenses",
    "current_emi_amount", "credit_score", "bank_balance", "emergency_fund",
    "requested_amount", "requested_tenure",
]
RAW_FEATURES = CATEGORICAL_RAW + NUMERIC_RAW

EXPENSE_COLS = [
    "monthly_rent", "school_fees", "college_fees", "travel_expenses",
    "groceries_utilities", "other_monthly_expenses",
]

# Allowed category values (used for validation + the app's dropdowns)
CATEGORY_VALUES = {
    "gender": ["Male", "Female"],
    "marital_status": ["Single", "Married"],
    "education": ["High School", "Graduate", "Post Graduate", "Professional"],
    "employment_type": ["Private", "Government", "Self-employed"],
    "company_type": ["Startup", "Small", "Mid-size", "Large Indian", "MNC"],
    "house_type": ["Rented", "Own", "Family"],
    "existing_loans": ["No", "Yes"],
    "emi_scenario": [
        "E-commerce Shopping EMI", "Home Appliances EMI", "Vehicle EMI",
        "Personal Loan EMI", "Education EMI",
    ],
}

# Loan amount / tenure limits per scenario (from the project brief)
SCENARIO_LIMITS = {
    "E-commerce Shopping EMI": {"amount": (10_000, 200_000), "tenure": (3, 24)},
    "Home Appliances EMI": {"amount": (20_000, 300_000), "tenure": (6, 36)},
    "Vehicle EMI": {"amount": (80_000, 1_500_000), "tenure": (12, 84)},
    "Personal Loan EMI": {"amount": (50_000, 1_000_000), "tenure": (12, 60)},
    "Education EMI": {"amount": (50_000, 500_000), "tenure": (6, 48)},
}

CREDIT_SCORE_RANGE = (300, 850)
