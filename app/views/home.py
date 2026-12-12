"""Landing page."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # find app_utils
from app_utils import C, STATUS, card, kpi, load_metadata, load_sample, models_available, page_setup

import plotly.graph_objects as go
import streamlit as st

page_setup()
meta = load_metadata()

st.markdown("""
<div class="hero">
  <h1>💳 EMIPredict AI</h1>
  <p>Instant EMI eligibility and affordable-EMI estimates for loan applicants,
     powered by machine learning trained on 404,800 financial profiles.</p>
  <span class="pill">5 lending scenarios</span><span class="pill">8 models compared</span>
  <span class="pill">MLflow tracked</span><span class="pill">Real-time scoring</span>
</div>""", unsafe_allow_html=True)

if not models_available():
    st.error("Model files not found in `models/`. Run `python -m src.train_models` first.")

if meta:
    clf, reg = meta["classification"], meta["regression"]
    k = st.columns(4)
    with k[0]:
        kpi("Eligibility accuracy", f"{clf['test_metrics']['test_accuracy']:.1%}", f"{clf['champion']} · test set")
    with k[1]:
        kpi("Macro F1", f"{clf['test_metrics']['test_f1_macro']:.3f}", "balanced across 3 classes")
    with k[2]:
        kpi("Max-EMI error (RMSE)", f"₹{reg['test_metrics']['test_rmse']:,.0f}", f"{reg['champion']} · target < ₹2,000")
    with k[3]:
        kpi("Variance explained", f"{reg['test_metrics']['test_r2']:.1%}", "R² on unseen applicants")

st.write("")
st.markdown('<div class="section-label">Start here</div>', unsafe_allow_html=True)
c = st.columns(4)
items = [
    ("🔮", "EMI Prediction", "Enter a profile and get the eligibility verdict, safe EMI and an affordable loan suggestion, updated live.", "views/prediction.py"),
    ("📊", "Data Explorer", "Filter the applicant base and explore what drives approval.", "views/explorer.py"),
    ("📈", "Model Performance", "Compare all 8 models, see why the champions won and browse MLflow runs.", "views/performance.py"),
    ("🗂️", "Data Management", "Create, read, update and delete applicant records, or score a CSV in bulk.", "views/data_management.py"),
]
for col, (icon, title, text, target) in zip(c, items):
    with col:
        card(icon, title, text)
        st.page_link(target, label=f"Open {title} →")

st.write("")
left, right = st.columns([1.1, 1])
with left:
    st.markdown("#### How it works")
    st.markdown("""
1. **Clean**: 404,800 raw records repaired (text-encoded numbers, 8 gender spellings, missing values, invalid credit scores).
2. **Engineer**: 23 features such as debt-to-income, affordability ratio, disposable income, liquidity and a composite risk score.
3. **Train & track**: 4 classifiers + 4 regressors logged to **MLflow**; the best is chosen on validation data, confirmed on a held-out test set and registered as `champion`.
4. **Serve**: champion pipelines score applicants in milliseconds in this app.
""")
with right:
    df = load_sample()
    share = df[C.CLF_TARGET].value_counts(normalize=True).reindex(C.CLASS_ORDER)
    fig = go.Figure(go.Pie(labels=[s.replace("_", " ") for s in share.index], values=share.values, hole=0.62,
                           marker=dict(colors=[STATUS[s] for s in share.index], line=dict(color="white", width=2)),
                           sort=False, textinfo="percent", textposition="inside", hovertemplate="%{label}: %{percent}<extra></extra>"))
    fig.update_layout(title="Applicant mix in the dataset", showlegend=True, height=340,
                      legend=dict(orientation="v", y=0.5, x=1.0, yanchor="middle"),
                      annotations=[dict(text="404.8K<br>applicants", showarrow=False, font_size=14)])
    st.plotly_chart(fig, width="stretch")
