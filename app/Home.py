"""EMIPredict AI - entry point & navigation.   Run:  streamlit run app/Home.py"""
import streamlit as st

st.set_page_config(page_title="EMIPredict AI", page_icon="💳", layout="wide",
                   initial_sidebar_state="expanded")

pages = {
    "Overview": [st.Page("views/home.py", title="Home", icon="🏠", default=True)],
    "Assess": [st.Page("views/prediction.py", title="EMI Prediction", icon="🔮", url_path="predict")],
    "Analyse": [st.Page("views/explorer.py", title="Data Explorer", icon="📊", url_path="explorer"),
                st.Page("views/performance.py", title="Model Performance", icon="📈", url_path="performance")],
    "Admin": [st.Page("views/data_management.py", title="Data Management", icon="🗂️", url_path="data")],
}
nav = st.navigation(pages)
with st.sidebar:
    st.markdown("**💳 EMIPredict AI** · intelligent financial risk assessment")
    st.caption("Models: XGBoost champions tracked with MLflow · Data: 404,800 applicant profiles")
nav.run()
