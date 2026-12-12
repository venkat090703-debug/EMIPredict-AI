# EMIPredict AI — Intelligent Financial Risk Assessment Platform

**Live app:** https://venkat090703-debug-emipredict-ai-apphome-pbbjpb.streamlit.app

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

## MLflow experiment tracking

**MLflow dashboard:** http://127.0.0.1:5000. This is a local link: it opens on the machine where the models were trained, once the MLflow server is running.

```bash
mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5000
```

| What | Name |
|---|---|
| Experiment: classification (4 models) | `EMI_Eligibility_Classification` |
| Experiment: regression (4 models) | `EMI_Max_Amount_Regression` |
| Registered model: classifier | `EMI_Eligibility_Classifier` v4, alias `champion` (XGBClassifier) |
| Registered model: regressor | `EMI_Max_EMI_Regressor` v4, alias `champion` (XGBRegressor) |

The MLflow database (`mlflow.db`) is not published. The results it tracks are in this repo instead:
* [Model comparison table](reports/model_comparison.csv): every model's validation and test metrics
* [Training log](reports/training_log.txt): the full training run output
* The **Model Performance** page of the [live app](https://venkat090703-debug-emipredict-ai-apphome-pbbjpb.streamlit.app/performance) shows the same comparison as charts.

## App pages (in order)
1. **EMI Prediction** (main feature) — enter your details and get a live eligibility verdict, safe EMI and recommendation
2. **Data Explorer** — interactive, filterable charts
3. **Model Performance** — model comparison, champion justification, MLflow runs and registry
4. **Data Management** — CRUD on applicant records (SQLite), batch CSV scoring, and a *How it works* guide

The home page holds only navigation buttons; every page has Back / Next buttons.

## Deployment
Streamlit Cloud → main file `app/Home.py`, Python 3.13, dependencies from `requirements.txt`.

## Documentation
* [Business impact report](reports/Business_Impact_Report.md) — time saved, error costs, counter-offer opportunity, recommendations
* [Data quality report](reports/data_quality_report.md) · [EDA report](reports/EDA_report.md) · [Model comparison](reports/model_comparison.csv)
