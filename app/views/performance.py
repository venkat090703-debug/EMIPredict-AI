"""Model comparison, champion selection and MLflow experiment dashboard."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # find app_utils
from app_utils import chart, C, CATEGORICAL, PRIMARY, ROOT, TEXT_2, kpi, load_metadata, page_header, page_nav, page_setup

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

page_setup("Model Performance", "📈")
page_header("views/performance.py", "Model Performance",
            "How good are the predictions? Eight machine-learning models were trained and compared on the same data. "
            "This page shows their scores, why XGBoost was chosen for both the eligibility decision and the EMI amount, "
            "the most important factors, and the MLflow experiment runs.")

meta = load_metadata()
if not meta:
    st.error("models/model_metadata.json not found. Run `python -m src.train_models`.")
    st.stop()

MODEL_COLORS = {}
BEST = "background-color: #e8c58e; color: #17171b; font-weight: 700"   # best value in each column
PAIR_H = 560


def color_for(name):
    if name not in MODEL_COLORS:
        MODEL_COLORS[name] = CATEGORICAL[len(MODEL_COLORS) % 4]
    return MODEL_COLORS[name]


def table(task):
    rows = pd.DataFrame(meta[task]["all_models"]).drop(columns=["run_id"])
    rows.columns = [c.replace("val_", "") for c in rows.columns]
    rows.insert(1, "champion", rows["model"] == meta[task]["champion"])
    return rows


tab_c, tab_r, tab_m = st.tabs([":material/category: Classification", ":material/show_chart: Regression",
                               ":material/science: MLflow runs"])

with tab_c:
    t = table("classification")
    clf = meta["classification"]
    st.markdown(f"**Champion:** `{clf['champion']}` - selected by highest **validation macro-F1** "
                "(the dataset is imbalanced; macro-F1 weights the rare High_Risk class equally). "
                f"Registered as `{clf['registry_name']}` v{clf['registry_version']} with alias `champion`.")
    tm = clf["test_metrics"]
    cols = st.columns(6)
    nice = {"accuracy": ("Accuracy", "test set", "target"),
            "precision_macro": ("Precision", "macro · test", "filter_center_focus"),
            "recall_macro": ("Recall", "macro · test", "radar"), "f1_macro": ("F1", "macro · test", "balance"),
            "f1_weighted": ("F1", "weighted · test", "scale"), "roc_auc_ovr": ("ROC-AUC", "one-vs-rest · test", "area_chart")}
    for col, (k, (lab, sub, ic)) in zip(cols, nice.items()):
        with col:
            kpi(lab, f"{tm['test_' + k]:.4f}", sub, small=True, icon=ic)
    st.write("")
    show = ["model", "champion", "accuracy", "precision_macro", "recall_macro", "f1_macro",
            "f1_weighted", "roc_auc_ovr", "f1_High_Risk", "train_time_sec"]
    st.dataframe(t[show].style.format(precision=4).highlight_max(
        subset=["accuracy", "f1_macro", "roc_auc_ovr"], props=BEST), width="stretch")
    long = t.melt(id_vars="model", value_vars=["accuracy", "f1_macro", "roc_auc_ovr"])
    for m in t["model"]:
        color_for(m)
    fig = px.bar(long, x="variable", y="value", color="model", barmode="group",
                 color_discrete_map=MODEL_COLORS, title="Validation metrics by model")
    fig.update_layout(yaxis_range=[min(0.5, long.value.min() - 0.05), 1], bargap=0.3, legend_title_text="",
                      height=420)
    chart(fig)
    left, right = st.columns(2)
    if "feature_importance_top20" in clf:
        fi = pd.Series(clf["feature_importance_top20"]).sort_values()
        fig = px.bar(fi, orientation="h", title=f"Top 20 features - {clf['champion']}",
                     color_discrete_sequence=[PRIMARY])
        fig.update_layout(showlegend=False, height=PAIR_H, xaxis_title="importance", yaxis_title="")
        chart(fig, left)
    if "test_confusion" in clf:
        cm = np.array(clf["test_confusion"])
        pct = cm / cm.sum(axis=1, keepdims=True)                      # colour = share of each true class
        names = [c.replace("_", " ") for c in C.CLASS_ORDER]
        fig = go.Figure(go.Heatmap(
            z=pct, x=names, y=names, zmin=0, zmax=1, colorscale=[[0, "#fdf8ec"], [1, "#c9962f"]],
            text=[[f"{n:,}<br>{p:.1%}" for n, p in zip(r_n, r_p)] for r_n, r_p in zip(cm, pct)],
            texttemplate="%{text}", textfont=dict(size=14, color="#17171b"), xgap=3, ygap=3,
            colorbar=dict(title="row %", tickformat=".0%"),
            hovertemplate="true %{y} → predicted %{x}<br>%{text}<extra></extra>"))
        fig.update_layout(title=f"Confusion matrix (test set) - {clf['champion']}", height=PAIR_H,
                          xaxis_title="predicted", yaxis_title="actual", yaxis_autorange="reversed")
        chart(fig, right)

with tab_r:
    t = table("regression")
    reg = meta["regression"]
    st.markdown(f"**Champion:** `{reg['champion']}` - selected by lowest **validation RMSE** "
                f"(project target: RMSE < ₹2,000). Registered as `{reg['registry_name']}` "
                f"v{reg['registry_version']} with alias `champion`.")
    tm = reg["test_metrics"]
    tiles = [("RMSE", f"₹{tm['test_rmse']:,.0f}", "target < ₹2,000", "straighten"),
             ("MAE", f"₹{tm['test_mae']:,.0f}", "average error", "difference"),
             ("R²", f"{tm['test_r2']:.4f}", "variance explained", "insights"),
             ("MAPE", f"{tm['test_mape']:.2f}%", "average % error", "percent")]
    for col, (lab, val, sub, ic) in zip(st.columns(4), tiles):
        with col:
            kpi(lab, val, sub, small=True, icon=ic)
    st.write("")
    show = ["model", "champion", "rmse", "mae", "r2", "mape", "train_time_sec"]
    st.dataframe(t[show].style.format(precision=3).highlight_min(subset=["rmse", "mae", "mape"], props=BEST),
                 width="stretch")
    MODEL_COLORS.clear()
    for m in t["model"]:
        color_for(m)
    fig = px.bar(t, x="model", y="rmse", color="model", color_discrete_map=MODEL_COLORS,
                 title="Validation RMSE (lower is better)", text_auto=",.0f")
    fig.add_hline(y=2000, line_dash="dash", line_color=TEXT_2, annotation_text="target ₹2,000")
    fig.update_layout(showlegend=False, bargap=0.4)
    chart(fig)
    img = ROOT / "reports/figures/models/champion_regressor_test.png"
    if img.exists():
        st.image(str(img), caption="Champion predictions vs actual on the TEST set")

with tab_m:
    db_file = ROOT / "mlflow.db"
    try:
        import mlflow
        have_mlflow = db_file.exists()
    except ImportError:
        have_mlflow = False
    if not have_mlflow:
        st.info("Live MLflow tracking data is only available where training was run (local machine). "
                "Start the UI locally with:\n\n"
                "`mlflow ui --backend-store-uri sqlite:///mlflow.db`  →  http://127.0.0.1:5000\n\n"
                "The tables on the other tabs come from `models/model_metadata.json`, exported at training time.")
    else:
        mlflow.set_tracking_uri(C.MLFLOW_TRACKING_URI)
        exp_name = st.radio("Experiment", [C.CLF_EXPERIMENT, C.REG_EXPERIMENT], horizontal=True)
        runs = mlflow.search_runs(experiment_names=[exp_name])
        keep = ["tags.mlflow.runName", "start_time", "status"] + \
               sorted(c for c in runs.columns if c.startswith("metrics.")) + ["tags.champion", "run_id"]
        st.dataframe(runs[[c for c in keep if c in runs.columns]], width="stretch")
        client = mlflow.MlflowClient()
        name = C.CLF_REGISTERED_NAME if exp_name == C.CLF_EXPERIMENT else C.REG_REGISTERED_NAME
        versions = client.search_model_versions(f"name='{name}'")
        champ = client.get_model_version_by_alias(name, "champion").version
        st.markdown(f"**Model registry - `{name}`**")
        st.dataframe(pd.DataFrame([{"version": v.version, "run_id": v.run_id, "status": v.status,
                                    "alias": "champion" if v.version == champ else ""} for v in versions]),
                     width="stretch")

page_nav("views/performance.py")
