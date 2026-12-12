"""Landing page: the app name and buttons to each part of the app - nothing else."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # find app_utils
from app_utils import FLOW, NAV_CSS, icon, mi, page_setup

import streamlit as st

page_setup()
st.markdown(NAV_CSS, unsafe_allow_html=True)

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
