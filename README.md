# EMIPredict AI — Intelligent Financial Risk Assessment Platform

Machine-learning platform that predicts, for a loan applicant:
1. **EMI eligibility** — `Eligible` / `High_Risk` / `Not_Eligible` (classification)
2. **Maximum safe monthly EMI** in INR (regression)

It was trained on 404,800 financial profiles across 5 EMI scenarios. Every experiment is tracked in **MLflow**, and the models are served through a multi-page **Streamlit** app.

## Results (held-out test set, 60,720 rows)

| Task | Champion | Score | Target |
|---|---|---|---|
| Eligibility | XGBoost Classifier | **98.64 % accuracy**, macro-F1 0.945, ROC-AUC 0.998 | > 90 % ✅ |
| Max EMI | XGBoost Regressor | **RMSE ₹576**, R² 0.9945, MAPE 4.5 % | RMSE < ₹2,000 ✅ |

Eight models were compared (Logistic/Linear Regression, Decision Tree, Random Forest and XGBoost for each task). See `reports/model_comparison.csv`.

## Quick start

```bash
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m src.data_preprocessing      # clean + split   (needs data/emi_prediction_dataset.csv)
python -m src.eda                     # EDA figures + report
python -m src.train_models            # train 8 models, MLflow tracking + registry
streamlit run app/Home.py             # web app
mlflow ui --backend-store-uri sqlite:///mlflow.db   # experiment dashboard
```

## App pages
* **EMI Prediction** — real-time eligibility and max-EMI check with a recommendation
* **Data Explorer** — interactive, filterable charts
* **Model Performance** — model comparison, champion justification, MLflow runs and registry
* **Data Management** — CRUD on applicant records (SQLite) and batch CSV scoring

## Deployment
Streamlit Cloud → main file `app/Home.py`, Python 3.13, dependencies from `requirements.txt`.

## Documentation
* **[TUTORIAL.md](TUTORIAL.md)** — a full step-by-step walkthrough of every stage, with reasoning
* [Business impact report](reports/Business_Impact_Report.md) — time saved, error costs, counter-offer opportunity, recommendations
* [Data quality report](reports/data_quality_report.md) · [EDA report](reports/EDA_report.md) · [Model comparison](reports/model_comparison.csv)
