"""Shared helpers, styling and UI components for every page."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:            # make `import src...` work on Streamlit Cloud
    sys.path.insert(0, str(ROOT))

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

from src import config as C
from src.viz_style import CATEGORICAL, GRID, PRIMARY, STATUS, TEXT, TEXT_2  # noqa: F401

# ---- Plotly defaults: one look for every chart ---------------------------------
_tpl = go.layout.Template(pio.templates["plotly_white"])
_tpl.layout.update(
    font=dict(family="Inter, Segoe UI, sans-serif", color=TEXT, size=13),
    # title pinned to the very top, legend sits between title and plot -> no overlap
    title=dict(font=dict(size=15, color=TEXT), x=0, xanchor="left", y=0.98, yref="container", yanchor="top"),
    colorway=CATEGORICAL,
    xaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID, tickfont=dict(color=TEXT_2)),
    yaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID, tickfont=dict(color=TEXT_2)),
    legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title_text=""),
    margin=dict(l=10, r=10, t=85, b=10),
    hoverlabel=dict(bgcolor="white", font_size=12),
)
pio.templates["emi"] = _tpl
pio.templates.default = "emi"

STATUS_LABEL = {"Eligible": "✅ Eligible", "High_Risk": "⚠️ High Risk", "Not_Eligible": "⛔ Not Eligible"}
STATUS_BG = {"Eligible": "#e7f7ea", "High_Risk": "#fdf0e9", "Not_Eligible": "#fcebeb"}

CSS = """
<style>
.block-container {padding-top: 2rem; max-width: 1400px;}
h1, h2, h3 {letter-spacing: -0.01em;}
.hero {background: linear-gradient(120deg, #0e3d7e 0%, #2370cd 60%, #338ced 100%);
       color: #fff; border-radius: 18px; padding: 2.1rem 2.4rem; margin-bottom: 1.4rem;}
.hero h1 {color: #fff; margin: 0 0 .35rem 0; font-size: 2.3rem;}
.hero p {color: #dbe9fb; font-size: 1.08rem; margin: 0;}
.hero .pill {display:inline-block; background: rgba(255,255,255,.16); border-radius: 999px;
             padding: .2rem .8rem; margin: .9rem .4rem 0 0; font-size: .85rem; color:#fff;}
.card {background: #fff; border: 1px solid #e6e6e6; border-radius: 14px; padding: 1.1rem 1.2rem;
       min-height: 240px; margin-bottom: .4rem; box-shadow: 0 1px 2px rgba(16,24,40,.04);}
.card h4 {margin: .2rem 0 .4rem 0; font-size: 1.05rem;}
.card p {color: #666; font-size: .92rem; margin: 0;}
.kpi {background: #fff; border: 1px solid #e6e6e6; border-radius: 14px; padding: 1rem 1.2rem;}
.kpi .label {color: #666; font-size: .82rem; text-transform: uppercase; letter-spacing: .04em;}
.kpi .value {font-size: 1.75rem; font-weight: 700; color: #191919; line-height: 1.25;}
.kpi .sub {color: #666; font-size: .82rem;}
.kpi.sm {padding: .75rem .9rem;}
.kpi.sm .value {font-size: 1.3rem;}
.kpi .sub.good {color:#0a7d1b;} .kpi .sub.bad {color:#c22f30;}
.verdict {border-radius: 16px; padding: 1.2rem 1.4rem; border: 1px solid; margin-bottom: .8rem;}
.verdict .title {font-size: 1.6rem; font-weight: 750; color: #191919;}
.verdict .conf {color: #444; font-size: .95rem;}
.section-label {color:#666; font-size:.8rem; text-transform:uppercase; letter-spacing:.06em;
                margin: .4rem 0 .2rem 0; font-weight:600;}
div[data-testid="stMetric"] {background:#fff; border:1px solid #e6e6e6; border-radius:14px; padding:.8rem 1rem;}
div[data-testid="stTabs"] button p {font-size: .95rem;}
</style>
"""


def page_setup(title: str = "", icon: str = ""):
    """Inject the shared CSS. (Page config is set once in Home.py.)"""
    st.markdown(CSS, unsafe_allow_html=True)


def kpi(label: str, value: str, sub: str = "", small: bool = False, tone: str = ""):
    st.markdown(f'<div class="kpi{' sm' if small else ''}"><div class="label">{label}</div><div class="value">{value}</div>'
                f'<div class="sub {tone}">{sub}</div></div>', unsafe_allow_html=True)


def card(icon: str, title: str, text: str):
    st.markdown(f'<div class="card"><div style="font-size:1.6rem">{icon}</div><h4>{title}</h4>'
                f'<p>{text}</p></div>', unsafe_allow_html=True)


def verdict(label: str, confidence: float):
    st.markdown(
        f'<div class="verdict" style="background:{STATUS_BG[label]};border-color:{STATUS[label]}">'
        f'<div class="title">{STATUS_LABEL[label]}</div>'
        f'<div class="conf">Model confidence <b>{">99.9%" if confidence > 0.999 else f"{confidence:.1%}"}</b></div></div>', unsafe_allow_html=True)


@st.cache_data(show_spinner="Loading data ...")
def load_sample() -> pd.DataFrame:
    return pd.read_parquet(C.APP_SAMPLE)


@st.cache_data
def load_metadata() -> dict:
    p = C.MODELS_DIR / "model_metadata.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def models_available() -> bool:
    return (C.MODELS_DIR / "best_classifier.joblib").exists() and (C.MODELS_DIR / "best_regressor.joblib").exists()


def inr(x) -> str:
    return "-" if x is None or pd.isna(x) else f"₹{x:,.0f}"
