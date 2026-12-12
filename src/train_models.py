"""Steps 4 & 5 - Train classification + regression models with MLflow tracking.

Run:  python -m src.train_models            (full training data)
      python -m src.train_models --sample 50000   (quick run)

What it does
  * trains 4 classifiers (emi_eligibility) and 4 regressors (max_monthly_emi)
  * logs params, metrics, plots and the fitted pipeline of EVERY model to MLflow
  * registers every model as a version in the MLflow Model Registry
  * picks the best model on the VALIDATION set, evaluates it on the TEST set,
    and gives it the registry alias "champion"
  * exports the champion pipelines to models/*.joblib for the Streamlit app
"""
import argparse
import json
import time
import warnings

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
from mlflow.models import infer_signature
from mlflow.tracking import MlflowClient
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, confusion_matrix, accuracy_score, classification_report,
                             f1_score, mean_absolute_error, mean_absolute_percentage_error,
                             precision_score, r2_score, recall_score, roc_auc_score,
                             root_mean_squared_error)
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from xgboost import XGBClassifier, XGBRegressor

from src import config as C
from src.feature_engineering import build_feature_pipeline

warnings.filterwarnings("ignore")
MODEL_FIG_DIR = C.FIGURES_DIR / "models"


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
def load_split(name: str, sample: int | None = None) -> pd.DataFrame:
    df = pd.read_parquet(C.PROCESSED_DIR / f"{name}.parquet")
    if sample and len(df) > sample:
        df = df.sample(sample, random_state=C.RANDOM_STATE)
    for col in C.CATEGORICAL_RAW + [C.CLF_TARGET]:          # string[pyarrow] -> object
        df[col] = df[col].astype(object).where(df[col].notna(), None)
    return df.reset_index(drop=True)


# ---------------------------------------------------------------------------
# Model zoo
# ---------------------------------------------------------------------------
def classifiers():
    rs = C.RANDOM_STATE
    return {
        "LogisticRegression": (True, LogisticRegression(max_iter=1000, C=1.0, random_state=rs)),
        "DecisionTreeClassifier": (False, DecisionTreeClassifier(max_depth=14, min_samples_leaf=20, random_state=rs)),
        "RandomForestClassifier": (False, RandomForestClassifier(
            n_estimators=120, max_depth=18, min_samples_leaf=5, n_jobs=-1, random_state=rs)),
        "XGBClassifier": (False, XGBClassifier(
            n_estimators=600, max_depth=8, learning_rate=0.08, subsample=0.9, colsample_bytree=0.8,
            tree_method="hist", n_jobs=-1, random_state=rs, eval_metric="mlogloss")),
    }


def regressors():
    rs = C.RANDOM_STATE
    return {
        "LinearRegression": (True, LinearRegression()),
        "DecisionTreeRegressor": (False, DecisionTreeRegressor(max_depth=16, min_samples_leaf=20, random_state=rs)),
        "RandomForestRegressor": (False, RandomForestRegressor(
            n_estimators=100, max_depth=18, min_samples_leaf=5, max_features=0.5, n_jobs=-1, random_state=rs)),
        "XGBRegressor": (False, XGBRegressor(
            n_estimators=900, max_depth=8, learning_rate=0.06, subsample=0.9, colsample_bytree=0.8,
            tree_method="hist", n_jobs=-1, random_state=rs)),
    }


def make_pipeline(model, scale: bool) -> Pipeline:
    return Pipeline([("features", build_feature_pipeline(scale=scale)), ("model", model)])


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------
def clf_metrics(y_true, y_pred, y_proba, prefix=""):
    return {
        f"{prefix}accuracy": accuracy_score(y_true, y_pred),
        f"{prefix}precision_macro": precision_score(y_true, y_pred, average="macro", zero_division=0),
        f"{prefix}recall_macro": recall_score(y_true, y_pred, average="macro", zero_division=0),
        f"{prefix}f1_macro": f1_score(y_true, y_pred, average="macro"),
        f"{prefix}f1_weighted": f1_score(y_true, y_pred, average="weighted"),
        f"{prefix}roc_auc_ovr": roc_auc_score(y_true, y_proba, multi_class="ovr", average="macro"),
    }


def reg_metrics(y_true, y_pred, prefix=""):
    return {
        f"{prefix}rmse": root_mean_squared_error(y_true, y_pred),
        f"{prefix}mae": mean_absolute_error(y_true, y_pred),
        f"{prefix}r2": r2_score(y_true, y_pred),
        f"{prefix}mape": mean_absolute_percentage_error(y_true, y_pred) * 100,
    }


# ---------------------------------------------------------------------------
# Plots (logged as MLflow artifacts)
# ---------------------------------------------------------------------------
def feature_importance(pipe: Pipeline) -> pd.Series | None:
    names = pipe.named_steps["features"].named_steps["preprocess"].get_feature_names_out()
    model = pipe.named_steps["model"]
    if hasattr(model, "feature_importances_"):
        vals = model.feature_importances_
    elif hasattr(model, "coef_"):
        coef = np.atleast_2d(model.coef_)
        vals = np.abs(coef).mean(axis=0)
    else:
        return None
    return pd.Series(vals, index=names).sort_values(ascending=False)


def plot_importance(imp: pd.Series, title: str, path):
    fig, ax = plt.subplots(figsize=(8, 7))
    imp.head(20)[::-1].plot.barh(ax=ax, color="#2a6f97")
    ax.set_title(title)
    ax.set_xlabel("importance")
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


def plot_confusion(y_true, y_pred, title, path):
    fig, ax = plt.subplots(figsize=(6, 5))
    ConfusionMatrixDisplay.from_predictions(
        y_true, y_pred, display_labels=C.CLASS_ORDER, cmap="Blues", ax=ax, values_format=",")
    ax.set_title(title)
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


def plot_regression(y_true, y_pred, title, path):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    idx = np.random.default_rng(0).choice(len(y_true), size=min(8000, len(y_true)), replace=False)
    yt, yp = np.asarray(y_true)[idx], np.asarray(y_pred)[idx]
    axes[0].scatter(yt, yp, s=4, alpha=0.3, color="#2a6f97")
    lim = [0, max(yt.max(), yp.max())]
    axes[0].plot(lim, lim, "r--", lw=1)
    axes[0].set_xlabel("actual max_monthly_emi"); axes[0].set_ylabel("predicted")
    axes[0].set_title("Predicted vs actual")
    axes[1].hist(yp - yt, bins=80, color="#2a6f97")
    axes[1].set_title("Residuals (pred - actual)")
    fig.suptitle(title); fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


# ---------------------------------------------------------------------------
# Training loops
# ---------------------------------------------------------------------------
def run_experiment(task: str, train, val, sample_tag: str):
    is_clf = task == "classification"
    experiment = C.CLF_EXPERIMENT if is_clf else C.REG_EXPERIMENT
    registered = C.CLF_REGISTERED_NAME if is_clf else C.REG_REGISTERED_NAME
    target = C.CLF_TARGET if is_clf else C.REG_TARGET
    mlflow.set_experiment(experiment)

    X_tr, X_va = train[C.RAW_FEATURES], val[C.RAW_FEATURES]
    if is_clf:
        label_to_id = {c: i for i, c in enumerate(C.CLASS_ORDER)}
        y_tr, y_va = train[target].map(label_to_id).values, val[target].map(label_to_id).values
    else:
        y_tr, y_va = train[target].values, val[target].values

    results = []
    for name, (scale, model) in (classifiers() if is_clf else regressors()).items():
        print(f"  -> {name} ...", end=" ", flush=True)
        pipe = make_pipeline(model, scale)
        with mlflow.start_run(run_name=name) as run:
            t0 = time.time()
            pipe.fit(X_tr, y_tr)
            train_time = time.time() - t0

            mlflow.set_tags({"task": task, "model_family": name, "training_rows": len(X_tr),
                             "data_version": sample_tag})
            params = {k: v for k, v in model.get_params().items()
                      if isinstance(v, (int, float, str, bool)) or v is None}
            params["feature_scaling"] = scale
            mlflow.log_params(params)

            if is_clf:
                proba = pipe.predict_proba(X_va)
                pred = proba.argmax(axis=1)
                metrics = clf_metrics(y_va, pred, proba, prefix="val_")
                fig_path = MODEL_FIG_DIR / f"cm_{name}.png"
                plot_confusion(y_va, pred, f"{name} - validation", fig_path)
                report = classification_report(y_va, pred, target_names=C.CLASS_ORDER, output_dict=True)
                mlflow.log_dict(report, "classification_report_val.json")
                for cls in C.CLASS_ORDER:
                    metrics[f"val_f1_{cls}"] = report[cls]["f1-score"]
            else:
                pred = pipe.predict(X_va)
                metrics = reg_metrics(y_va, pred, prefix="val_")
                fig_path = MODEL_FIG_DIR / f"reg_{name}.png"
                plot_regression(y_va, pred, f"{name} - validation", fig_path)
            metrics["train_time_sec"] = train_time
            mlflow.log_metrics(metrics)
            mlflow.log_artifact(str(fig_path), "plots")

            imp = feature_importance(pipe)
            if imp is not None:
                imp_path = MODEL_FIG_DIR / f"fi_{task}_{name}.png"
                plot_importance(imp, f"{name} - top 20 features", imp_path)
                mlflow.log_artifact(str(imp_path), "plots")
                mlflow.log_dict(imp.round(6).to_dict(), "feature_importance.json")

            example = X_tr.head(5)
            signature = infer_signature(example, pipe.predict(example))
            # cloudpickle + code_paths: the pipeline uses our own functions from
            # src/feature_engineering.py, so ship that package with the model.
            mlflow.sklearn.log_model(pipe, name="model", signature=signature,
                                     input_example=example, registered_model_name=registered,
                                     serialization_format="cloudpickle",
                                     code_paths=[str(C.ROOT / "src")])
            results.append({"model": name, "run_id": run.info.run_id, **metrics, "pipeline": pipe})
        main_metric = metrics["val_f1_macro"] if is_clf else metrics["val_rmse"]
        print(f"{'macro-F1' if is_clf else 'RMSE'} = {main_metric:.4f}  ({train_time:.0f}s)")
    return results


def select_best(results, is_clf):
    # Classification: macro-F1 (the dataset is imbalanced: High_Risk is only ~4%,
    # so accuracy alone would hide a model that ignores that class).
    # Regression: lowest RMSE (the project target is RMSE < 2000 INR).
    key = "val_f1_macro" if is_clf else "val_rmse"
    return sorted(results, key=lambda r: r[key], reverse=is_clf)[0]


def finalize(best, task, test, client: MlflowClient):
    is_clf = task == "classification"
    registered = C.CLF_REGISTERED_NAME if is_clf else C.REG_REGISTERED_NAME
    pipe = best["pipeline"]
    X_te = test[C.RAW_FEATURES]
    with mlflow.start_run(run_id=best["run_id"]):
        if is_clf:
            y_te = test[C.CLF_TARGET].map({c: i for i, c in enumerate(C.CLASS_ORDER)}).values
            proba = pipe.predict_proba(X_te)
            pred = proba.argmax(axis=1)
            test_metrics = clf_metrics(y_te, pred, proba, prefix="test_")
            path = MODEL_FIG_DIR / "champion_classifier_confusion_test.png"
            plot_confusion(y_te, pred, f"Champion {best['model']} - TEST", path)
            extra = {"test_confusion": confusion_matrix(y_te, pred, labels=range(len(C.CLASS_ORDER))).tolist()}
        else:
            y_te = test[C.REG_TARGET].values
            pred = pipe.predict(X_te)
            test_metrics = reg_metrics(y_te, pred, prefix="test_")
            path = MODEL_FIG_DIR / "champion_regressor_test.png"
            plot_regression(y_te, pred, f"Champion {best['model']} - TEST", path)
            extra = {}
        mlflow.log_metrics(test_metrics)
        mlflow.log_artifact(str(path), "plots")
        mlflow.set_tag("champion", "true")

    # Registry: alias the champion's version
    versions = client.search_model_versions(f"name='{registered}'")
    version = next(v.version for v in versions if v.run_id == best["run_id"])
    client.set_registered_model_alias(registered, "champion", version)
    client.set_model_version_tag(registered, version, "selected_by",
                                 "val_f1_macro" if is_clf else "val_rmse")
    client.update_registered_model(
        registered, description=f"Champion = {best['model']} (version {version}). "
                                f"Selected on validation set; test metrics logged on the run.")

    # Export for the Streamlit app (cloud cannot reach a local MLflow server)
    fname = "best_classifier.joblib" if is_clf else "best_regressor.joblib"
    joblib.dump(pipe, C.MODELS_DIR / fname, compress=3)
    return test_metrics, version, extra


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", type=int, default=None, help="train on N rows (quick run)")
    args = ap.parse_args()

    C.MODELS_DIR.mkdir(exist_ok=True)
    MODEL_FIG_DIR.mkdir(parents=True, exist_ok=True)
    mlflow.set_tracking_uri(C.MLFLOW_TRACKING_URI)
    client = MlflowClient()
    for exp in (C.CLF_EXPERIMENT, C.REG_EXPERIMENT):        # artifacts stored under ./mlruns
        if client.get_experiment_by_name(exp) is None:
            client.create_experiment(exp, artifact_location=f"{C.MLFLOW_ARTIFACT_ROOT}/{exp}")

    train = load_split("train", args.sample)
    val = load_split("val")
    test = load_split("test")
    tag = f"train_rows={len(train)}"
    print(f"train={len(train):,}  val={len(val):,}  test={len(test):,}")

    summary = {}
    for task in ("classification", "regression"):
        is_clf = task == "classification"
        print(f"\n=== {task.upper()} ===")
        results = run_experiment(task, train, val, tag)
        best = select_best(results, is_clf)
        test_metrics, version, extra = finalize(best, task, test, client)
        print(f"  champion: {best['model']} (registry v{version})  test: "
              + ", ".join(f"{k}={v:.4f}" for k, v in test_metrics.items()))
        summary[task] = {
            "champion": best["model"], "registry_name": C.CLF_REGISTERED_NAME if is_clf else C.REG_REGISTERED_NAME,
            "registry_version": version, "test_metrics": test_metrics,
            "selection_metric": "val_f1_macro" if is_clf else "val_rmse",
            "all_models": [{k: v for k, v in r.items() if k != "pipeline"} for r in results],
            **extra,
        }
        imp = feature_importance(best["pipeline"])
        if imp is not None:
            summary[task]["feature_importance_top20"] = imp.head(20).round(5).to_dict()

    summary["class_order"] = C.CLASS_ORDER
    summary["trained_on_rows"] = len(train)
    (C.MODELS_DIR / "model_metadata.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    rows = []
    for task in ("classification", "regression"):
        for r in summary[task]["all_models"]:
            rows.append({"task": task, **{k: v for k, v in r.items() if k != "run_id"},
                         "champion": r["model"] == summary[task]["champion"]})
    pd.DataFrame(rows).to_csv(C.REPORTS_DIR / "model_comparison.csv", index=False)
    print("\nSaved models/best_classifier.joblib, models/best_regressor.joblib, "
          "models/model_metadata.json, reports/model_comparison.csv")


if __name__ == "__main__":
    main()
