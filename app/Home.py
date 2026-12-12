"""EMIPredict AI - entry point & top navigation.   Run:  streamlit run app/Home.py"""
import streamlit as st

st.set_page_config(page_title="EMIPredict AI", page_icon=":material/account_balance:", layout="wide",
                   initial_sidebar_state="collapsed")

pages = [
    st.Page("views/home.py", title="Home", icon=":material/home:", default=True),
    st.Page("views/prediction.py", title="EMI Prediction", icon=":material/online_prediction:", url_path="predict"),
    st.Page("views/explorer.py", title="Data Explorer", icon=":material/query_stats:", url_path="explorer"),
    st.Page("views/performance.py", title="Model Performance", icon=":material/model_training:", url_path="performance"),
    st.Page("views/data_management.py", title="Data Management", icon=":material/database:", url_path="data"),
]
st.navigation(pages, position="top").run()
