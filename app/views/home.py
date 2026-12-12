"""Landing page: the app name and buttons to each part of the app - nothing else."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # find app_utils
from app_utils import FLOW, NAV_CSS, page_setup

import streamlit as st

page_setup()
st.markdown(NAV_CSS, unsafe_allow_html=True)

st.markdown("""
<div class="hero" style="text-align:center;padding:3.2rem 2rem 2.6rem 2rem">
  <div class="eyebrow">Intelligent financial risk assessment</div>
  <h1 style="font-size:4.2rem">EMIPredict AI</h1>
</div>""", unsafe_allow_html=True)

pages = {path: (label, icon) for path, label, icon in FLOW}

# 1. The main feature - one big button
with st.container(key="home_main"):
    label, icon = pages["views/prediction.py"]
    if st.button(f"{icon}  {label}", type="primary", width="stretch"):
        st.switch_page("views/prediction.py")

st.write("")

# 2-4. The rest of the app, in order
with st.container(key="home_more"):
    for col, path in zip(st.columns(3), ["views/explorer.py", "views/performance.py",
                                         "views/data_management.py"]):
        label, icon = pages[path]
        if col.button(f"{icon}  {label}", width="stretch", key=f"home_{path}"):
            st.switch_page(path)
