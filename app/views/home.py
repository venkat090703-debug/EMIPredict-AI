"""Landing page."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # find app_utils
from app_utils import (BG, C, GOLD, STATUS, TEXT, TEXT_2, card, kpi, load_metadata, load_sample,
                       models_available, page_setup)

import plotly.graph_objects as go
import streamlit as st

page_setup()
meta = load_metadata()

st.markdown("""
<div class="hero">
  <div class="eyebrow">Intelligent financial risk assessment</div>
  <h1>EMIPredict AI</h1>
  <p>Instant EMI eligibility decisions and safe-EMI estimates for every loan applicant,
     learned from 404,800 financial profiles across five lending scenarios.</p>
  <div class="chips"><span class="chip">98.6% accurate decisions</span><span class="chip">₹576 EMI error</span>
  <span class="chip">0.14 s per applicant</span><span class="chip">MLflow-tracked models</span></div>
</div>""", unsafe_allow_html=True)

if not models_available():
    st.error("Model files not found in `models/`. Run `python -m src.train_models` first.")

if meta:
    clf, reg = meta["classification"], meta["regression"]
    k = st.columns(4)
    with k[0]:
        kpi("Eligibility accuracy", f"{clf['test_metrics']['test_accuracy']:.1%}", f"{clf['champion']} · unseen test set")
    with k[1]:
        kpi("Macro F1", f"{clf['test_metrics']['test_f1_macro']:.3f}", "balanced across 3 classes")
    with k[2]:
        kpi("Max-EMI error (RMSE)", f"₹{reg['test_metrics']['test_rmse']:,.0f}", "target below ₹2,000")
    with k[3]:
        kpi("Variance explained", f"{reg['test_metrics']['test_r2']:.1%}", f"{reg['champion']} · R²")

st.markdown('<div class="section-label" style="margin-top:1.6rem">Explore the platform</div>', unsafe_allow_html=True)
items = [
    ("01", "EMI Prediction", "Score an applicant live: verdict, safe EMI, risk gauge, budget and what-if tenure.", "views/prediction.py"),
    ("02", "Data Explorer", "Filter the applicant base and see what drives approval.", "views/explorer.py"),
    ("03", "Model Performance", "Compare all 8 models, see why the champions won, browse MLflow runs.", "views/performance.py"),
    ("04", "Data Management", "Create, read, update and delete records, or score a CSV in bulk.", "views/data_management.py"),
]
for col, (num, title, text, target) in zip(st.columns(4), items):
    with col:
        card(num, title, text)
        st.page_link(target, label=f"Open {title}  →")

st.write("")
left, right = st.columns([1.15, 1], gap="large")
with left:
    st.markdown('<div class="section-label">How it works</div>', unsafe_allow_html=True)
    steps = [
        ("Clean", "404,800 raw records repaired: text-encoded numbers, 8 gender spellings, missing values, invalid credit scores."),
        ("Engineer", "23 features: debt-to-income, affordability ratio, disposable income, liquidity and a composite risk score."),
        ("Train & track", "4 classifiers + 4 regressors logged to MLflow; the best are chosen on validation data and registered as <i>champion</i>."),
        ("Serve", "The champion pipelines score applicants in milliseconds inside this app."),
    ]
    for i, (h, t) in enumerate(steps, 1):
        st.markdown(f'<div style="display:flex;gap:1rem;margin:.2rem 0 1rem 0">'
                    f'<div style="font-family:Cormorant Garamond,Georgia,serif;color:{GOLD};font-size:1.6rem;'
                    f'min-width:2rem">{i}</div><div><b style="color:{TEXT}">{h}</b>'
                    f'<div style="color:{TEXT_2};font-size:.93rem">{t}</div></div></div>', unsafe_allow_html=True)
with right:
    df = load_sample()
    share = df[C.CLF_TARGET].value_counts(normalize=True).reindex(C.CLASS_ORDER)
    fig = go.Figure(go.Pie(labels=[s.replace("_", " ") for s in share.index], values=share.values, hole=0.66,
                           marker=dict(colors=[STATUS[s] for s in share.index], line=dict(color=BG, width=3)),
                           sort=False, textinfo="percent", textposition="inside",
                           hovertemplate="%{label}: %{percent}<extra></extra>"))
    fig.update_layout(title="Applicant mix in the dataset", showlegend=True, height=340,
                      legend=dict(orientation="v", y=0.5, x=1.0, yanchor="middle"),
                      annotations=[dict(text=f"<span style='font-size:22px;color:{GOLD}'>404.8K</span><br>applicants",
                                        showarrow=False, font=dict(size=13, color=TEXT_2))])
    st.plotly_chart(fig, width="stretch", theme=None)
