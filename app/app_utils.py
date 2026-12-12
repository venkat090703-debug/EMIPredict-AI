"""Shared helpers, dark & gold theme and UI components for every page."""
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

# ---- Theme tokens (dark & gold) -------------------------------------------------
BG = "#0f0f11"          # app background
SURFACE = "#17171b"     # cards / panels
SURFACE_2 = "#1f1f25"   # raised elements
BORDER = "#2c2a26"
GOLD = "#d4af37"        # brand accent
GOLD_LIGHT = "#f1d47a"
GOLD_DEEP = "#8a6d1d"
TEXT = "#ece6d6"        # warm off-white
TEXT_2 = "#a39d8f"      # muted
GRID = "#2a2a30"
NEUTRAL = "#5d5a54"     # outflows / neutral marks

PRIMARY = GOLD          # single-series charts use the brand gold
# Categorical slots - the reference palette's dark-mode steps (validated on a dark surface)
CATEGORICAL = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"]
# Eligibility is a state -> status palette (all clear 3:1 on dark), always shown with a text label
STATUS = {"Eligible": "#0aac23", "High_Risk": "#f18a59", "Not_Eligible": "#dc3c3d"}
STATUS_TINT = {"Eligible": "rgba(10,172,35,.12)", "High_Risk": "rgba(241,138,89,.13)",
               "Not_Eligible": "rgba(220,60,61,.13)"}
DIVERGING = [[0, "#338ced"], [0.5, "#2a2a30"], [1, GOLD]]   # blue  <- neutral ->  gold
STATUS_LABEL = {"Eligible": "✅ Eligible", "High_Risk": "⚠️ High Risk", "Not_Eligible": "⛔ Not Eligible"}

# ---- Plotly template ---------------------------------------------------------------
_tpl = go.layout.Template(pio.templates["plotly_dark"])
_tpl.layout.update(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, Segoe UI, sans-serif", color=TEXT, size=13),
    title=dict(font=dict(size=20, color=GOLD_LIGHT, family="Cormorant Garamond, Georgia, serif"),
               x=0, xanchor="left", y=0.98, yref="container", yanchor="top"),
    colorway=CATEGORICAL,
    xaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID, tickfont=dict(color=TEXT_2)),
    yaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID, tickfont=dict(color=TEXT_2)),
    legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title_text="", font=dict(color=TEXT_2)),
    margin=dict(l=10, r=10, t=85, b=10),
    hoverlabel=dict(bgcolor=SURFACE_2, bordercolor=GOLD, font=dict(color=TEXT, size=12)),
)
pio.templates["emi_dark_gold"] = _tpl
pio.templates.default = "emi_dark_gold"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');
html, body, [class*="css"] {{font-family: 'Inter', 'Segoe UI', sans-serif;}}
.stApp {{background: radial-gradient(1200px 500px at 85% -10%, rgba(212,175,55,.08), transparent 60%), {BG};}}
.block-container {{padding-top: 4.2rem; max-width: 1380px;}}
h1, h2, h3, h4 {{font-family: 'Cormorant Garamond', Georgia, serif !important; color: {TEXT}; letter-spacing: .01em;}}
.kpi .value, .card .num, .verdict .title, .hero h1 {{font-variant-numeric: lining-nums tabular-nums; font-feature-settings: 'lnum' 1;}}
h1 {{font-weight: 700 !important;}}
h1 span, h2 span {{color: inherit;}}
.gold {{color: {GOLD};}}
.eyebrow {{color: {GOLD}; font-size: .74rem; letter-spacing: .22em; text-transform: uppercase; font-weight: 600;}}
.page-head {{border-bottom: 1px solid {BORDER}; padding-bottom: .9rem; margin-bottom: 1.3rem;}}
.page-head h1 {{margin: .15rem 0 .2rem 0; font-size: 2.6rem;}}
.page-head p {{color: {TEXT_2}; margin: 0;}}

.hero {{position: relative; overflow: hidden; border: 1px solid rgba(212,175,55,.35); border-radius: 22px;
        padding: 2.6rem 2.8rem; margin-bottom: 1.6rem;
        background: linear-gradient(135deg, #17171b 0%, #121214 55%, #1d1810 100%);}}
.hero:after {{content: ""; position: absolute; right: -120px; top: -120px; width: 380px; height: 380px;
              background: radial-gradient(circle, rgba(212,175,55,.22), transparent 65%);}}
.hero h1 {{font-size: 3.4rem; margin: .3rem 0 .5rem 0; line-height: 1.05;
           background: linear-gradient(90deg, {GOLD_LIGHT}, {GOLD} 45%, #b8901f);
           -webkit-background-clip: text; -webkit-text-fill-color: transparent;}}
.hero p {{color: {TEXT_2}; font-size: 1.1rem; max-width: 760px; margin: 0;}}
.hero .chips {{margin-top: 1.3rem;}}
.chip {{display: inline-block; border: 1px solid rgba(212,175,55,.45); color: {GOLD_LIGHT}; border-radius: 999px;
        padding: .25rem .85rem; margin: 0 .45rem .45rem 0; font-size: .82rem; background: rgba(212,175,55,.06);}}

.card {{background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 16px; padding: 1.3rem 1.3rem;
        min-height: 230px; margin-bottom: .5rem; transition: border-color .2s, transform .2s;}}
.card:hover {{border-color: {GOLD}; transform: translateY(-2px);}}
.card .num {{font-family: 'Cormorant Garamond', Georgia, serif; color: {GOLD}; font-size: 1.9rem; line-height: 1;}}
.card h4 {{margin: .6rem 0 .45rem 0; font-size: 1.35rem;}}
.card p {{color: {TEXT_2}; font-size: .92rem; margin: 0;}}

.kpi {{background: {SURFACE}; border: 1px solid {BORDER}; border-top: 2px solid {GOLD};
       border-radius: 14px; padding: 1rem 1.2rem;}}
.kpi .label {{color: {TEXT_2}; font-size: .74rem; text-transform: uppercase; letter-spacing: .12em;}}
.kpi .value {{font-family: 'Cormorant Garamond', Georgia, serif; font-size: 2.2rem; font-weight: 700;
              color: {GOLD_LIGHT}; line-height: 1.15;}}
.kpi .sub {{color: {TEXT_2}; font-size: .8rem;}}
.kpi.sm {{padding: .75rem .95rem;}}
.kpi.sm .value {{font-size: 1.6rem;}}
.kpi .sub.good {{color: #3ccf55;}} .kpi .sub.bad {{color: #ff7a7b;}}

.verdict {{border-radius: 16px; padding: 1.2rem 1.4rem; border: 1px solid; border-left-width: 6px; margin-bottom: .8rem;}}
.verdict .title {{font-family: 'Cormorant Garamond', Georgia, serif; font-size: 2rem; font-weight: 700; color: {TEXT};}}
.verdict .conf {{color: {TEXT_2}; font-size: .95rem;}}
.section-label {{color: {GOLD}; font-size: .74rem; text-transform: uppercase; letter-spacing: .2em;
                 margin: .6rem 0 .5rem 0; font-weight: 600;}}

div[data-testid="stMetric"] {{background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 14px; padding: .8rem 1rem;}}
div[data-testid="stMetricValue"] {{color: {GOLD_LIGHT};}}
div[data-testid="stTabs"] button[aria-selected="true"] p {{color: {GOLD};}}
div[data-testid="stForm"], div[data-testid="stExpander"] {{border-color: {BORDER}; background: {SURFACE};}}
.stButton > button {{border: 1px solid rgba(212,175,55,.45); background: {SURFACE}; color: {TEXT};}}
.stButton > button:hover {{border-color: {GOLD}; color: {GOLD};}}
.stButton > button[kind="primary"] {{background: linear-gradient(90deg, #b8901f, {GOLD}); color: #121214;
                                     border: none; font-weight: 600;}}
a[data-testid="stPageLink-NavLink"] p {{color: {GOLD} !important;}}
</style>
"""


def page_setup(title: str = "", icon: str = ""):
    """Inject the shared CSS. (Page config is set once in Home.py.)"""
    st.markdown(CSS, unsafe_allow_html=True)


def page_header(eyebrow: str, title: str, subtitle: str = ""):
    st.markdown(f'<div class="page-head"><div class="eyebrow">{eyebrow}</div><h1>{title}</h1>'
                f'<p>{subtitle}</p></div>', unsafe_allow_html=True)


def kpi(label: str, value: str, sub: str = "", small: bool = False, tone: str = ""):
    st.markdown(f'<div class="kpi{" sm" if small else ""}"><div class="label">{label}</div>'
                f'<div class="value">{value}</div><div class="sub {tone}">{sub}</div></div>',
                unsafe_allow_html=True)


def card(num: str, title: str, text: str):
    st.markdown(f'<div class="card"><div class="num">{num}</div><h4>{title}</h4><p>{text}</p></div>',
                unsafe_allow_html=True)


def verdict(label: str, confidence: float):
    conf = ">99.9%" if confidence > 0.999 else f"{confidence:.1%}"
    st.markdown(
        f'<div class="verdict" style="background:{STATUS_TINT[label]};border-color:{STATUS[label]}">'
        f'<div class="title">{STATUS_LABEL[label]}</div>'
        f'<div class="conf">Model confidence <b>{conf}</b></div></div>', unsafe_allow_html=True)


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


# ---- Navigation: one order for the whole app ------------------------------------------
# (path relative to Home.py, label, icon) in the user's hierarchy
FLOW = [
    ("views/home.py", "Home", "🏠"),
    ("views/prediction.py", "EMI Prediction", "🔮"),
    ("views/explorer.py", "Data Explorer", "📊"),
    ("views/performance.py", "Model Performance", "📈"),
    ("views/data_management.py", "Data Management", "🗂️"),
]

NAV_CSS = f"""
<style>
.st-key-pagenav {{border-top: 1px solid {BORDER}; margin-top: 2.2rem; padding-top: 1.1rem;}}
.st-key-pagenav .stButton > button {{height: 3.1rem;}}
.st-key-pagenav .stButton > button p {{font-size: 1rem;}}
.st-key-home_main .stButton > button p {{font-size: 2.1rem; font-family: 'Cormorant Garamond', Georgia, serif; font-weight: 700;}}
.st-key-home_more .stButton > button p {{font-size: 1.45rem; font-family: 'Cormorant Garamond', Georgia, serif; font-weight: 600;}}
.st-key-home_main .stButton > button {{box-shadow: 0 8px 30px rgba(212,175,55,.25);}}
.st-key-home_main .stButton > button {{height: 7.5rem; font-size: 1.9rem; border-radius: 18px;
    font-family: 'Cormorant Garamond', Georgia, serif; font-weight: 700; letter-spacing: .02em;}}
.st-key-home_more .stButton > button {{height: 5.2rem; font-size: 1.3rem; border-radius: 16px;
    font-family: 'Cormorant Garamond', Georgia, serif; font-weight: 600;}}
</style>
"""


def page_nav(current: str):
    """Back / Next buttons at the bottom of a page, following FLOW."""
    st.markdown(NAV_CSS, unsafe_allow_html=True)
    idx = [p for p, _, _ in FLOW].index(current)
    prev_page = FLOW[idx - 1] if idx > 0 else None
    next_page = FLOW[idx + 1] if idx + 1 < len(FLOW) else FLOW[0]
    with st.container(key="pagenav"):
        a, _, b = st.columns([1, 2, 1])
        if prev_page and a.button(f"← {prev_page[2]} {prev_page[1]}", key="nav_prev", width="stretch"):
            st.switch_page(prev_page[0])
        label = f"Next: {next_page[2]} {next_page[1]} →" if next_page[0] != FLOW[0][0] else "🏠 Back to Home"
        if b.button(label, key="nav_next", type="primary", width="stretch"):
            st.switch_page(next_page[0])


def how_it_works():
    """The 'How it works' column shown on the Data Management page."""
    steps = [
        ("Clean", "404,800 raw records repaired: text-encoded numbers, 8 gender spellings, missing values and invalid credit scores."),
        ("Explore", "Approval drivers analysed: affordability, existing loans, housing, credit and loan scenario."),
        ("Engineer", "23 features built: debt-to-income, affordability ratio, disposable income, liquidity and a risk score."),
        ("Train & track", "4 classifiers and 4 regressors trained and logged in MLflow; the best on validation data were registered as champion."),
        ("Predict", "The champion XGBoost models score each applicant in about 0.14 s on the EMI Prediction page."),
        ("Store", "Applications can be saved, edited and deleted here, or a whole CSV scored in one go."),
    ]
    html = [f'<div class="card" style="min-height:0"><div class="eyebrow">How it works</div>']
    for i, (h, t) in enumerate(steps, 1):
        html.append(f'<div style="display:flex;gap:.8rem;margin-top:1rem">'
                    f'<div style="font-family:Cormorant Garamond,Georgia,serif;color:{GOLD};font-size:1.5rem;'
                    f'line-height:1;min-width:1.4rem">{i}</div><div><b style="color:{TEXT}">{h}</b>'
                    f'<div style="color:{TEXT_2};font-size:.88rem">{t}</div></div></div>')
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)
