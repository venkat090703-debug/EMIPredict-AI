"""Landing page: the app name and buttons to each part of the app, over a decorative gold finance backdrop."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # find app_utils
from app_utils import FLOW, NAV_CSS, icon, mi, page_setup

import streamlit as st

page_setup()
st.markdown(NAV_CSS, unsafe_allow_html=True)

# ---- decorative background: gold currency / inflation motifs (pure CSS + SVG, no image files) ----------
# (Material icon, left %, top %, size px, rotation deg, opacity, float duration s)
MOTIFS = [
    ("currency_rupee", 4, 18, 88, -12, .22, 7), ("trending_up", 90, 16, 96, 0, .22, 8),
    ("savings", 7, 52, 78, 8, .18, 9), ("percent", 93, 48, 70, 10, .2, 6),
    ("paid", 15, 80, 64, -6, .2, 8), ("candlestick_chart", 84, 78, 84, 0, .18, 10),
    ("payments", 30, 70, 58, 14, .16, 7), ("account_balance", 70, 66, 62, 0, .16, 9),
    ("currency_exchange", 50, 86, 56, 0, .16, 8), ("monitoring", 22, 36, 48, -8, .14, 11),
    ("attach_money", 78, 34, 54, 12, .16, 7), ("request_quote", 60, 76, 46, -10, .14, 10),
    ("stacked_line_chart", 40, 92, 52, 0, .14, 9), ("euro", 97, 88, 46, -14, .14, 8),
    ("account_balance_wallet", 2, 90, 50, 6, .14, 10), ("show_chart", 96, 4, 50, 0, .14, 7),
]
# big serif glyphs that read as "money" at a glance
GLYPHS = [("₹", 11, 24, 190, -10, .07), ("₹", 86, 58, 230, 8, .06), ("%", 46, 70, 150, 0, .05), ("$", 63, 18, 120, 12, .05)]

# a rising "inflation" line with a glowing area underneath, plus faint price bars
pts = [(0, 330), (90, 318), (180, 322), (270, 300), (360, 305), (450, 282), (540, 288), (630, 262), (720, 268),
       (810, 238), (900, 244), (990, 210), (1080, 214), (1170, 176), (1260, 160), (1350, 120), (1440, 92)]
line = " ".join(f"{x},{y}" for x, y in pts)
bars = "".join(f'<rect x="{x - 18}" y="{y + 20}" width="36" height="{400 - y - 20}" rx="6" fill="url(#bar)"/>'
               for x, y in pts[1:-1:2])
SVG = f"""<svg class="bg-chart" viewBox="0 0 1440 400" preserveAspectRatio="none" aria-hidden="true"><defs>
<linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d4af37" stop-opacity=".30"/><stop offset="1" stop-color="#d4af37" stop-opacity="0"/></linearGradient>
<linearGradient id="stroke" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8a6d1d"/><stop offset=".6" stop-color="#d4af37"/><stop offset="1" stop-color="#f7e19a"/></linearGradient>
<linearGradient id="bar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d4af37" stop-opacity=".16"/><stop offset="1" stop-color="#d4af37" stop-opacity="0"/></linearGradient>
</defs>{bars}<polygon points="0,400 {line} 1440,400" fill="url(#area)"/>
<polyline points="{line}" fill="none" stroke="url(#stroke)" stroke-width="3" vector-effect="non-scaling-stroke" style="filter: drop-shadow(0 0 6px rgba(212,175,55,.6))"/></svg>"""

icons = "".join(
    f'<span class="motif mi" style="left:{x}%;top:{y}%;font-size:{s}px;opacity:{o};--r:{r}deg;'
    f'animation-duration:{d}s;animation-delay:-{i * 0.7:.1f}s">{name}</span>'
    for i, (name, x, y, s, r, o, d) in enumerate(MOTIFS))
glyphs = "".join(
    f'<span class="glyph" style="left:{x}%;top:{y}%;font-size:{s}px;opacity:{o};--r:{r}deg">{g}</span>'
    for g, x, y, s, r, o in GLYPHS)

st.markdown(f"""
<style>
.home-bg {{position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden;}}
.home-bg .motif, .home-bg .glyph {{position: absolute; color: #d4af37; transform: rotate(var(--r));
    text-shadow: 0 0 18px rgba(212,175,55,.45);}}
.home-bg .motif {{animation: drift ease-in-out infinite alternate;}}
.home-bg .glyph {{font-family: 'Cormorant Garamond', Georgia, serif; font-weight: 700; line-height: 1;
    background: linear-gradient(160deg, #f7e19a, #d4af37 50%, #8a6d1d); -webkit-background-clip: text;
    -webkit-text-fill-color: transparent; text-shadow: none;}}
.home-bg .bg-chart {{position: absolute; left: 0; right: 0; bottom: 0; width: 100%; height: 42vh; opacity: .9;}}
@keyframes drift {{from {{transform: translateY(0) rotate(var(--r));}}
                   to {{transform: translateY(-14px) rotate(calc(var(--r) + 4deg));}}}}
@media (prefers-reduced-motion: reduce) {{.home-bg .motif {{animation: none;}}}}
@media (max-width: 640px) {{.home-bg .motif {{font-size: 40px !important;}} .home-bg .glyph {{font-size: 90px !important;}}
    .home-bg .bg-chart {{height: 30vh;}}}}
/* page content stays above the backdrop */
.hero, .st-key-home_main, .st-key-home_more {{position: relative; z-index: 2;}}
</style>
<div class="home-bg">{SVG}{glyphs}{icons}</div>
""", unsafe_allow_html=True)

st.markdown(f"""
<div class="hero">
  <div class="logo">{mi("account_balance")}</div>
  <div class="eyebrow">Intelligent financial risk assessment</div>
  <h1>EMIPredict AI</h1>
</div>""", unsafe_allow_html=True)

labels = {path: label for path, label, _ in FLOW}

# 1. The main feature - one big button
with st.container(key="home_main"):
    if st.button(labels["views/prediction.py"], icon=icon("views/prediction.py"), type="primary", width="stretch"):
        st.switch_page("views/prediction.py")

st.write("")

# 2-4. The rest of the app, in order
with st.container(key="home_more"):
    for col, path in zip(st.columns(3, gap="medium"), ["views/explorer.py", "views/performance.py",
                                                        "views/data_management.py"]):
        if col.button(labels[path], icon=icon(path), width="stretch", key=f"home_{path}"):
            st.switch_page(path)
