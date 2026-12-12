"""Shared helpers, the onyx & ivory theme (2/3 dark, 1/3 light, gold accents) and UI components.

Dark: page, navigation, banners, inputs, tabs, tables, buttons.  Light: KPI cards, result card, charts.
"""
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

# ---- Theme tokens ------------------------------------------------------------------
# Light content plane ...
BG = "#0e0e11"          # dark page background
CARD = "#ffffff"        # cards, charts, inputs
LINE = "#e6e1d6"        # hairline borders on light cards
D_SURF = "#18181d"      # dark panels, buttons
D_LINE = "#2e2c28"      # hairline borders on dark
INK = "#17171b"         # primary text
INK_2 = "#5f5b52"       # secondary text (5.9:1 on white)
GRID = "#ece9e2"
# ... dark chrome (nav bar, banners, primary buttons)
ONYX = "#121216"
ONYX_2 = "#1d1d23"
ON_DARK = "#ece6d6"
ON_DARK_2 = "#a39d8f"
# ... gold accent
GOLD = "#d4af37"        # on dark surfaces
GOLD_LIGHT = "#f1d47a"
GOLD_MARK = "#b8901f"   # chart marks on white
GOLD_INK = "#8a6d1d"    # gold text on white (4.9:1)
GOLD_TINT = "#faf3dc"
# ---- gradients (same palette, blended) ----
G_LIGHT = "linear-gradient(160deg, #ffffff 0%, #fbf8f0 60%, #f5eedb 100%)"            # white -> ivory -> pale gold
G_CHAMP = "linear-gradient(150deg, #e8c58e 0%, #c99654 55%, #a06c33 100%)"            # bronze (KPI, result, tiles)
# champagne alternative: "linear-gradient(150deg, #fbf1d6 0%, #f1dfae 55%, #e5c77f 100%)"
G_CHART = "linear-gradient(160deg, #fffaf0 0%, #f8eed6 100%)"                         # pale champagne behind charts
CHAMP_LINE = "#b98444"
G_DARK = "linear-gradient(160deg, #1f1f26 0%, #16161b 55%, #1c1912 100%)"             # onyx -> warm onyx
G_GOLD = "linear-gradient(135deg, #f7e19a 0%, #d4af37 50%, #a8841c 100%)"             # light gold -> deep gold
G_GOLD_SOFT = "linear-gradient(135deg, #fbf1cf, #f1dc93)"

TEXT, TEXT_2 = INK, INK_2   # names kept for the pages
SURFACE = CARD
NEUTRAL = "#a8a397"         # outflows / neutral marks
PRIMARY = GOLD_MARK         # single-series charts use the brand gold
# Categorical slots - the reference palette's light-mode steps, fixed order
CATEGORICAL = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
# Eligibility is a state -> status palette, always shown with an icon + text label
STATUS = {"Eligible": "#0aac23", "High_Risk": "#f18a59", "Not_Eligible": "#dc3c3d"}
STATUS_TINT = {"Eligible": "rgba(10,172,35,.08)", "High_Risk": "rgba(241,138,89,.10)",
               "Not_Eligible": "rgba(220,60,61,.08)"}
STATUS_ICON = {"Eligible": "verified", "High_Risk": "warning", "Not_Eligible": "block"}
STATUS_LABEL = {"Eligible": "Eligible", "High_Risk": "High Risk", "Not_Eligible": "Not Eligible"}
DIVERGING = [[0, "#257de0"], [0.5, "#efefef"], [1, GOLD_MARK]]   # blue <- neutral gray -> gold

# ---- Plotly template ---------------------------------------------------------------
_tpl = go.layout.Template(pio.templates["plotly_white"])
_tpl.layout.update(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",   # the card behind carries the gradient
    font=dict(family="Inter, Segoe UI, sans-serif", color=INK, size=13),
    title=dict(font=dict(size=16, color=INK, family="Inter, Segoe UI, sans-serif", weight=600),
               x=0, xanchor="left", y=0.97, yref="container", yanchor="top"),
    colorway=CATEGORICAL,
    xaxis=dict(gridcolor=GRID, zerolinecolor="#c2c2c2", linecolor="#c2c2c2", tickfont=dict(color=INK_2)),
    yaxis=dict(gridcolor=GRID, zerolinecolor="#c2c2c2", linecolor="#c2c2c2", tickfont=dict(color=INK_2)),
    legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, title_text="", font=dict(color=INK_2)),
    margin=dict(l=10, r=10, t=80, b=10),
    hoverlabel=dict(bgcolor=ONYX, bordercolor=GOLD, font=dict(color=ON_DARK, size=12)),
)
pio.templates["emi_ivory"] = _tpl
pio.templates.default = "emi_ivory"

SHADOW = "0 1px 2px rgba(0,0,0,.25), 0 10px 28px rgba(0,0,0,.35)"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Inter:wght@400;500;600;700&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@20..48,400,0..1,0&display=block');
html, body, [class*="css"] {{font-family: 'Inter', 'Segoe UI', sans-serif;}}
.stApp {{background: radial-gradient(1100px 520px at 92% -6%, rgba(212,175,55,.14), transparent 60%),
    radial-gradient(900px 600px at -10% 110%, rgba(212,175,55,.08), transparent 60%),
    linear-gradient(180deg, #0c0c0f 0%, #131218 45%, #17140e 100%) fixed;}}
.block-container {{padding-top: 4.6rem; max-width: 1380px;}}
h1, h2, h3, h4 {{color: {ON_DARK};}}
.mi {{font-family: 'Material Symbols Rounded'; font-weight: normal; font-style: normal; line-height: 1;
       letter-spacing: normal; text-transform: none; display: inline-block; white-space: nowrap;
       -webkit-font-smoothing: antialiased; font-feature-settings: 'liga'; vertical-align: middle;}}
.kpi .value, .verdict .title, .page-hero h1 {{font-variant-numeric: lining-nums tabular-nums;}}

/* ---- top navigation: onyx bar --------------------------------------------------- */
header[data-testid="stHeader"] {{background: linear-gradient(90deg, {ONYX}, #1a1814 60%, {ONYX});
    border-bottom: 1px solid rgba(212,175,55,.35); box-shadow: 0 4px 18px rgba(0,0,0,.18);}}
header[data-testid="stHeader"] a[data-testid="stTopNavLink"] p,
header[data-testid="stHeader"] a[data-testid="stTopNavLink"] span {{color: {ON_DARK_2} !important;}}
header[data-testid="stHeader"] a[data-testid="stTopNavLink"]:hover {{background: rgba(212,175,55,.10);}}
header[data-testid="stHeader"] a[data-testid="stTopNavLink"][aria-current="page"] {{background: rgba(212,175,55,.16);
    box-shadow: inset 0 -2px 0 {GOLD};}}
header[data-testid="stHeader"] a[data-testid="stTopNavLink"][aria-current="page"] p,
header[data-testid="stHeader"] a[data-testid="stTopNavLink"][aria-current="page"] span {{color: {GOLD_LIGHT} !important;}}
header[data-testid="stHeader"] button, header[data-testid="stHeader"] svg {{color: {ON_DARK_2}; fill: {ON_DARK_2};}}

/* ---- page banner (dark) ------------------------------------------------------------- */
.page-hero {{position: relative; overflow: hidden; border-radius: 20px; padding: 1.7rem 2rem 1.6rem 2rem;
    margin-bottom: 1.5rem; color: {ON_DARK}; box-shadow: 0 14px 34px rgba(0,0,0,.35); border: 1px solid rgba(212,175,55,.28);
    background:
      radial-gradient(520px 220px at 100% 0%, rgba(212,175,55,.22), transparent 70%),
      linear-gradient(rgba(255,255,255,.025) 1px, transparent 1px) 0 0 / 28px 28px,
      linear-gradient(90deg, rgba(255,255,255,.025) 1px, transparent 1px) 0 0 / 28px 28px,
      linear-gradient(135deg, {ONYX_2} 0%, {ONYX} 60%, #1d1810 100%);}}
.page-hero .row {{display: flex; align-items: center; gap: 1.1rem;}}
.page-hero .badge {{width: 58px; height: 58px; border-radius: 16px; display: grid; place-items: center; flex: none;
    background: linear-gradient(135deg, {GOLD_LIGHT}, {GOLD} 55%, #a8841c); color: {ONYX};
    box-shadow: 0 6px 18px rgba(212,175,55,.35);}}
.page-hero .badge .mi {{font-size: 32px;}}
.page-hero h1 {{font-family: 'Cormorant Garamond', Georgia, serif !important; font-size: 2.5rem !important;
    font-weight: 700 !important; color: #fff !important; margin: 0 !important; padding: 0 !important; line-height: 1.05;}}
.page-hero p.sub {{color: {ON_DARK_2}; margin: .95rem 0 0 0; max-width: 980px; font-size: .97rem; line-height: 1.55;}}
.page-hero p.sub b {{color: {ON_DARK};}}
.eyebrow {{color: {GOLD}; font-size: .72rem; letter-spacing: .22em; text-transform: uppercase; font-weight: 600;}}
.stepper {{display: flex; gap: .35rem; margin-left: auto; align-self: flex-start;}}
.stepper .st {{display: flex; align-items: center; gap: .35rem; padding: .32rem .7rem; border-radius: 999px;
    font-size: .74rem; color: {ON_DARK_2}; border: 1px solid rgba(255,255,255,.08); white-space: nowrap;}}
.stepper .st .mi {{font-size: 16px;}}
.stepper .st.on {{color: {ONYX}; background: {GOLD}; border-color: {GOLD}; font-weight: 600;}}
.stepper .st.done {{color: {GOLD_LIGHT}; border-color: rgba(212,175,55,.35);}}
@media (max-width: 1200px) {{.stepper {{display: none;}}}}


/* ---- home hero ------------------------------------------------------------------------ */
.hero {{position: relative; overflow: hidden; border-radius: 26px; text-align: center;
    padding: 3.6rem 2rem 3.1rem 2rem; margin-bottom: 1.8rem; box-shadow: 0 20px 50px rgba(0,0,0,.4); border: 1px solid rgba(212,175,55,.30);
    background:
      radial-gradient(600px 260px at 50% -10%, rgba(212,175,55,.30), transparent 70%),
      radial-gradient(380px 380px at 105% 110%, rgba(212,175,55,.16), transparent 70%),
      linear-gradient(rgba(255,255,255,.03) 1px, transparent 1px) 0 0 / 32px 32px,
      linear-gradient(90deg, rgba(255,255,255,.03) 1px, transparent 1px) 0 0 / 32px 32px,
      linear-gradient(160deg, {ONYX_2}, {ONYX} 65%, #1d1810);}}
.hero .logo {{width: 74px; height: 74px; border-radius: 22px; margin: 0 auto 1.1rem auto; display: grid;
    place-items: center; color: {ONYX}; background: linear-gradient(135deg, {GOLD_LIGHT}, {GOLD} 55%, #a8841c);
    box-shadow: 0 0 0 8px rgba(212,175,55,.10), 0 10px 30px rgba(212,175,55,.35);}}
.hero .logo .mi {{font-size: 42px;}}
.hero h1 {{font-family: 'Cormorant Garamond', Georgia, serif !important; font-size: 4.4rem !important; font-weight: 700 !important;
    margin: .35rem 0 0 0 !important; line-height: 1.05; padding: 0 !important;
    background: linear-gradient(90deg, {GOLD_LIGHT}, {GOLD} 45%, #b8901f);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;}}

/* ---- cards & KPIs ---------------------------------------------------------------------- */
.card {{background: {G_LIGHT}; border: 1px solid {LINE}; border-radius: 16px; padding: 1.3rem 1.35rem;
    box-shadow: {SHADOW}; margin-bottom: .6rem;}}
.kpi {{background: {G_CHAMP}; border: 1px solid {CHAMP_LINE}; min-height: 7.4rem; border-radius: 16px; padding: 1rem 1.15rem;
    box-shadow: {SHADOW}; display: flex; gap: .9rem; align-items: flex-start; height: 100%;
    transition: transform .15s, box-shadow .15s, border-color .15s;}}
.kpi:hover {{transform: translateY(-2px); border-color: rgba(212,175,55,.6);}}
.kpi .ic {{width: 42px; height: 42px; border-radius: 12px; display: grid; place-items: center; flex: none;
    background: linear-gradient(150deg, {ONYX_2}, {ONYX}); color: {GOLD_LIGHT}; box-shadow: 0 4px 12px rgba(18,18,22,.30);}}
.kpi .ic .mi {{font-size: 24px;}}
.kpi .label {{color: #3a2810; font-size: .72rem; text-transform: uppercase; letter-spacing: .1em; font-weight: 600;}}
.kpi .value {{font-size: 1.85rem; font-weight: 700; color: {INK}; line-height: 1.2; letter-spacing: -.01em;}}
.kpi .sub {{color: #3a2810; font-size: .78rem; margin-top: .1rem;}}
.kpi.sm {{padding: .8rem .9rem; gap: .7rem; min-height: 6.2rem;}}
.kpi.sm .ic {{width: 36px; height: 36px; border-radius: 10px;}}
.kpi.sm .ic .mi {{font-size: 20px;}}
.kpi.sm .value {{font-size: 1.35rem;}}
.kpi .sub.good {{color: #0b4a12; font-weight: 700;}} .kpi .sub.bad {{color: #6e120e; font-weight: 700;}}

.verdict {{background: {G_CHAMP}; border: 1px solid {CHAMP_LINE}; border-left: 6px solid; border-radius: 16px;
    padding: 1.1rem 1.3rem; box-shadow: {SHADOW}; display: flex; gap: 1rem; align-items: center; height: 100%;}}
.verdict .vi {{width: 54px; height: 54px; border-radius: 50%; display: grid; place-items: center; flex: none; color: #fff;}}
.verdict .vi .mi {{font-size: 32px; font-variation-settings: 'FILL' 1;}}
.verdict .cap {{color: #3a2810; font-size: .72rem; text-transform: uppercase; letter-spacing: .12em; font-weight: 600;}}
.verdict .title {{font-size: 1.75rem; font-weight: 700; color: {INK}; line-height: 1.15;}}
.verdict .conf {{color: #3a2810; font-size: .88rem;}}
.section-label {{display: flex; align-items: center; gap: .45rem; color: {GOLD}; font-size: .74rem;
    text-transform: uppercase; letter-spacing: .18em; margin: .5rem 0 .6rem 0; font-weight: 700;}}
.section-label .mi {{font-size: 18px;}}
.section-label:after {{content: ""; flex: 1; height: 1px; background: linear-gradient(90deg, rgba(212,175,55,.6), transparent); margin-left: .4rem;}}

/* ---- equal-height rows: containers keyed "eq_..." stretch their cards to the tallest column ---- */
[class*="st-key-eq_"] [data-testid="stColumn"] > [data-testid="stVerticalBlock"] {{height: 100%;}}
[class*="st-key-eq_"] [data-testid="stElementContainer"]:has(.verdict, .kpi) {{flex: 1 1 auto;}}
[class*="st-key-eq_"] [data-testid="stElementContainer"]:has(.verdict, .kpi) [data-testid="stMarkdown"],
[class*="st-key-eq_"] [data-testid="stElementContainer"]:has(.verdict, .kpi) [data-testid="stMarkdown"] > div,
[class*="st-key-eq_"] [data-testid="stElementContainer"]:has(.verdict, .kpi) [data-testid="stMarkdownContainer"] {{height: 100%;}}
/* Streamlit gives markdown a -16px bottom margin; cards must sit exactly in their slot */
[data-testid="stMarkdownContainer"]:has(> .kpi, > .verdict, > .card) {{margin-bottom: 0 !important;}}
[data-testid="stTab"]:focus, [data-testid="stTab"]:focus-visible {{outline: none !important; box-shadow: none !important;}}

/* ---- Streamlit widgets ------------------------------------------------------------------ */
[data-testid="stPlotlyChart"] {{background: {G_CHART}; border: 1px solid {LINE}; border-radius: 16px;
    padding: .55rem .75rem .35rem .75rem; box-shadow: {SHADOW};}}
div[data-baseweb="select"] > div, div[data-baseweb="input"], div[data-baseweb="input"] input,
div[data-baseweb="base-input"], [data-testid="stFileUploaderDropzone"] {{
    background: linear-gradient(160deg, #22222a, #18181d 70%, #1d1a14) !important;}}
[data-testid="stDataFrame"] {{border: 1px solid {D_LINE}; border-radius: 12px; overflow: hidden; box-shadow: {SHADOW};}}
div[data-testid="stMetric"] {{background: {D_SURF}; border: 1px solid {D_LINE}; border-radius: 14px; padding: .8rem 1rem;
    box-shadow: {SHADOW};}}
[data-testid="stTab"] p {{font-weight: 500; color: {ON_DARK_2};}}
[data-testid="stTab"][aria-selected="true"] p {{color: {ON_DARK}; font-weight: 600;}}
[data-testid="stTab"] .react-aria-SelectionIndicator {{background: {G_GOLD} !important; height: 3px;}}
[data-testid="stTab"][aria-selected="true"] [data-testid="stIconMaterial"] {{color: {GOLD};}}
div[data-testid="stForm"] {{background: {G_DARK}; border: 1px solid {D_LINE}; border-radius: 16px; box-shadow: {SHADOW};}}
div[data-testid="stExpander"] details {{background: {G_DARK}; border-color: {D_LINE}; border-radius: 14px;}}

.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {{
    background: {G_DARK}; color: {ON_DARK}; border: 1px solid #3a362e; border-radius: 12px; font-weight: 500;
    box-shadow: 0 1px 2px rgba(0,0,0,.3); transition: all .15s;}}
.stButton > button:hover, .stDownloadButton > button:hover, .stFormSubmitButton > button:hover {{
    border-color: {GOLD}; color: {GOLD_LIGHT};
    background: linear-gradient(160deg, #2a2620, #1b1915 60%, #2a2416);}}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primaryFormSubmit"] {{
    background: {G_GOLD}; color: {ONYX}; border: none;
    font-weight: 700; box-shadow: 0 6px 20px rgba(212,175,55,.22);}}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primaryFormSubmit"]:hover {{
    color: {ONYX}; box-shadow: 0 8px 28px rgba(212,175,55,.38); background: linear-gradient(135deg, #f7e19a, {GOLD_LIGHT} 45%, {GOLD});}}
.stButton > button:disabled {{opacity: .45;}}
/* ---- responsive: tablets (<= 1024px) and phones (<= 640px) ----------------------------- */
@media (max-width: 1200px) {{
  /* the two-panel pages (prediction, data management) become one column */
  .st-key-split > div > [data-testid="stHorizontalBlock"] {{flex-direction: column;}}
  .st-key-split > div > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{width: 100% !important; flex: 1 1 100% !important;}}
}}
@media (max-width: 1024px) {{
  .block-container {{padding-left: 1.4rem; padding-right: 1.4rem;}}
  /* KPI rows of 4-6 tiles wrap into a 2-up grid */
  [data-testid="stHorizontalBlock"]:has(.kpi) {{flex-wrap: wrap; row-gap: 1rem;}}
  [data-testid="stHorizontalBlock"]:has(.kpi) > [data-testid="stColumn"] {{flex: 1 1 calc(50% - 1rem) !important;
      min-width: calc(50% - 1rem) !important;}}
  .page-hero h1 {{font-size: 2.1rem !important;}}
}}
@media (max-width: 640px) {{
  .block-container {{padding: 4.2rem .8rem 2rem .8rem;}}
  .hero {{padding: 2.2rem 1rem 2rem 1rem; border-radius: 20px;}}
  .hero h1 {{font-size: clamp(2rem, 10.5vw, 2.7rem) !important; white-space: nowrap;}}
  .hero .logo {{width: 58px; height: 58px; border-radius: 18px;}}
  .hero .logo .mi {{font-size: 32px;}}
  .eyebrow {{font-size: .64rem; letter-spacing: .16em;}}
  .page-hero {{padding: 1.15rem 1.1rem; border-radius: 16px;}}
  .page-hero .row {{gap: .8rem;}}
  .page-hero .badge {{width: 44px; height: 44px; border-radius: 12px;}}
  .page-hero .badge .mi {{font-size: 24px;}}
  .page-hero h1 {{font-size: 1.75rem !important;}}
  .page-hero p.sub {{font-size: .88rem; margin-top: .7rem;}}
  /* phones: KPI tiles full width, a little tighter */
  [data-testid="stHorizontalBlock"]:has(.kpi) > [data-testid="stColumn"] {{flex: 1 1 100% !important; min-width: 100% !important;}}
  .kpi {{padding: .85rem 1rem;}}
  .kpi .value {{font-size: 1.55rem;}}
  .verdict .title {{font-size: 1.45rem;}}
  [data-testid="stPlotlyChart"] {{padding: .35rem .3rem .2rem .3rem; border-radius: 14px;}}
  .modebar-container {{display: none !important;}}   /* the chart toolbar covers titles on small screens */
  /* tabs scroll sideways instead of squeezing */
  [data-testid="stTabs"] [role="tablist"] {{overflow-x: auto; scrollbar-width: none;}}
}}
</style>
"""


def page_setup(title: str = "", icon: str = ""):
    """Inject the shared CSS. (Page config is set once in Home.py.)"""
    st.markdown(CSS, unsafe_allow_html=True)


def is_phone() -> bool:
    """True when the visitor's browser reports a phone (used to give charts more room for legends)."""
    try:
        ua = st.context.headers.get("User-Agent", "") or ""
    except Exception:
        return False
    return any(k in ua for k in ("iPhone", "Android", "Mobile", "Mobi"))


def chart(fig, where=st):
    """Render a Plotly figure in the theme. On phones the legend wraps onto more rows, so the top margin grows
    to keep it clear of the title."""
    if is_phone():
        fig.update_layout(margin_t=max(fig.layout.margin.t or 0, 130),
                          title_font_size=15)
    where.plotly_chart(fig, width="stretch", theme=None)


def mi(name: str, size: int | None = None) -> str:
    """Inline Material Symbols icon for custom HTML."""
    style = f' style="font-size:{size}px"' if size else ""
    return f'<span class="mi"{style}>{name}</span>'


def page_header(current: str, title: str, subtitle: str = ""):
    """Dark banner: icon badge, step eyebrow, title, the 4-step flow and a one-paragraph brief."""
    steps = FLOW[1:]
    idx = [p for p, _, _ in steps].index(current)
    eyebrow = f"Step {idx + 1} of {len(steps)} · {STEP_ROLE[current]}"
    pills = "".join(
        f'<div class="st {"on" if i == idx else "done" if i < idx else ""}">{mi(icon)}{label}</div>'
        for i, (_, label, icon) in enumerate(steps))
    st.markdown(
        f'<div class="page-hero"><div class="row"><div class="badge">{mi(FLOW_ICON[current])}</div>'
        f'<div><div class="eyebrow">{eyebrow}</div><h1>{title}</h1></div>'
        f'<div class="stepper">{pills}</div></div><p class="sub">{subtitle}</p></div>',
        unsafe_allow_html=True)


def section(label: str, icon: str = ""):
    st.markdown(f'<div class="section-label">{mi(icon) if icon else ""}{label}</div>', unsafe_allow_html=True)


def kpi(label: str, value: str, sub: str = "", small: bool = False, tone: str = "", icon: str = ""):
    ic = f'<div class="ic">{mi(icon)}</div>' if icon else ""
    st.markdown(f'<div class="kpi{" sm" if small else ""}">{ic}<div><div class="label">{label}</div>'
                f'<div class="value">{value}</div><div class="sub {tone}">{sub}</div></div></div>',
                unsafe_allow_html=True)


def verdict(label: str, confidence: float):
    conf = ">99.9%" if confidence > 0.999 else f"{confidence:.1%}"
    st.markdown(
        f'<div class="verdict" style="border-left-color:{STATUS[label]};background:linear-gradient(90deg,'
        f'{STATUS_TINT[label]},transparent 70%),{G_CHAMP}"><div class="vi" style="background:{STATUS[label]}">'
        f'{mi(STATUS_ICON[label])}</div><div><div class="cap">Model decision</div>'
        f'<div class="title">{STATUS_LABEL[label]}</div>'
        f'<div class="conf">Confidence <b>{conf}</b></div></div></div>', unsafe_allow_html=True)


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
# (path relative to Home.py, label, Material Symbols icon name) in the user's hierarchy
FLOW = [
    ("views/home.py", "Home", "home"),
    ("views/prediction.py", "EMI Prediction", "online_prediction"),
    ("views/explorer.py", "Data Explorer", "query_stats"),
    ("views/performance.py", "Model Performance", "model_training"),
    ("views/data_management.py", "Data Management", "database"),
]
FLOW_ICON = {p: i for p, _, i in FLOW}
STEP_ROLE = {"views/prediction.py": "Main feature", "views/explorer.py": "Analyse",
             "views/performance.py": "Behind the predictions", "views/data_management.py": "Admin"}


def icon(path: str) -> str:
    """Streamlit icon string (`:material/...:`) for a page in FLOW."""
    return f":material/{FLOW_ICON[path]}:"


NAV_CSS = f"""
<style>
.st-key-pagenav {{border-top: 1px solid {D_LINE}; margin-top: 2.2rem; padding-top: 1.2rem;}}
.st-key-pagenav .stButton > button {{height: 3.2rem;}}
.st-key-pagenav .stButton > button p {{font-size: 1rem;}}

.st-key-home_main .stButton > button {{height: 7.6rem; border-radius: 22px; position: relative; overflow: hidden;
    background: radial-gradient(500px 160px at 50% 0%, rgba(255,255,255,.35), transparent 70%),
                linear-gradient(135deg, {GOLD_LIGHT}, {GOLD} 55%, #a8841c);
    border: none; box-shadow: 0 16px 40px rgba(212,175,55,.22), 0 0 0 6px rgba(212,175,55,.10);}}
.st-key-home_main .stButton > button:hover {{transform: translateY(-2px);
    box-shadow: 0 20px 48px rgba(212,175,55,.28), 0 0 0 6px rgba(212,175,55,.14);}}
.st-key-home_main .stButton > button p {{font-size: 2.2rem; font-family: 'Cormorant Garamond', Georgia, serif;
    font-weight: 700; letter-spacing: .02em; color: {ONYX};}}
.st-key-home_main .stButton > button [data-testid="stIconMaterial"] {{font-size: 2.6rem; color: {ONYX}; margin-right: .7rem;}}

.st-key-home_more .stButton > button {{height: 6.4rem; border-radius: 18px; background: {G_CHAMP}; border: 1px solid {CHAMP_LINE};
    box-shadow: {SHADOW};}}
.st-key-home_more .stButton > button:hover {{transform: translateY(-3px); border-color: {GOLD}; background: {G_CHAMP};
    box-shadow: 0 14px 32px rgba(18,18,22,.10), inset 0 -3px 0 {GOLD};}}
.st-key-home_more .stButton > button p {{font-size: 1.5rem; font-family: 'Cormorant Garamond', Georgia, serif;
    font-weight: 700; color: {INK};}}
.st-key-home_more .stButton > button [data-testid="stIconMaterial"] {{font-size: 2.1rem; color: {ONYX}; margin-right: .6rem;}}
@media (max-width: 640px) {{
  .st-key-home_main .stButton > button {{height: 5.2rem; border-radius: 18px;}}
  .st-key-home_main .stButton > button p {{font-size: 1.65rem;}}
  .st-key-home_main .stButton > button [data-testid="stIconMaterial"] {{font-size: 2rem;}}
  .st-key-home_more .stButton > button {{height: 4.4rem; border-radius: 16px;}}
  .st-key-home_more .stButton > button p {{font-size: 1.3rem;}}
  .st-key-pagenav [data-testid="stColumn"]:nth-child(2) {{display: none;}}   /* drop the empty spacer */
}}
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
        if prev_page and a.button(f"Back: {prev_page[1]}", icon=":material/arrow_back:", key="nav_prev",
                                  width="stretch"):
            st.switch_page(prev_page[0])
        last = next_page[0] == FLOW[0][0]
        if b.button("Back to Home" if last else f"Next: {next_page[1]}",
                    icon=":material/home:" if last else ":material/arrow_forward:",
                    key="nav_next", type="primary", width="stretch"):
            st.switch_page(next_page[0])


def how_it_works():
    """The 'How it works' column shown on the Data Management page: a vertical timeline."""
    steps = [
        ("cleaning_services", "Clean", "404,800 raw records repaired: text-encoded numbers, 8 gender spellings, missing values and invalid credit scores."),
        ("travel_explore", "Explore", "Approval drivers analysed: affordability, existing loans, housing, credit and loan scenario."),
        ("construction", "Engineer", "23 features built: debt-to-income, affordability ratio, disposable income, liquidity and a risk score."),
        ("model_training", "Train & track", "4 classifiers and 4 regressors trained and logged in MLflow; the best on validation data were registered as champion."),
        ("bolt", "Predict", "The champion XGBoost models score each applicant in about 0.14 s on the EMI Prediction page."),
        ("database", "Store", "Applications can be saved, edited and deleted here, or a whole CSV scored in one go."),
    ]
    html = [f'<div class="card" style="background:linear-gradient(180deg,{ONYX_2},{ONYX});border-color:rgba(212,175,55,.35)">'
            f'<div class="eyebrow" style="display:flex;gap:.4rem;align-items:center">{mi("account_tree", 18)}How it works</div>']
    for i, (ic, h, t) in enumerate(steps):
        line = "" if i == len(steps) - 1 else ('<div style="position:absolute;left:17px;top:38px;bottom:-14px;'
                                               'width:2px;background:rgba(212,175,55,.25)"></div>')
        html.append(f'<div style="position:relative;display:flex;gap:.85rem;margin-top:1.05rem">{line}'
                    f'<div style="width:36px;height:36px;border-radius:10px;flex:none;display:grid;place-items:center;'
                    f'background:rgba(212,175,55,.14);color:{GOLD};border:1px solid rgba(212,175,55,.35)">{mi(ic, 20)}</div>'
                    f'<div><b style="color:{ON_DARK}">{i + 1}. {h}</b>'
                    f'<div style="color:{ON_DARK_2};font-size:.85rem;line-height:1.45">{t}</div></div></div>')
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)
