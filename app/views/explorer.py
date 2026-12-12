"""Interactive exploration of the (sampled) financial dataset."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # find app_utils
from app_utils import chart, C, DIVERGING, PRIMARY, STATUS, kpi, load_sample, page_header, page_nav, page_setup, section

import plotly.express as px
import streamlit as st

from src.feature_engineering import add_features

page_setup("Data Explorer", "📊")
page_header("views/explorer.py", "Data Explorer",
            "See what drives loan approval. Use the filters (loan type, employment, housing, salary) and every "
            "number and chart updates: approval share by scenario, financial drivers, correlations and the raw rows. "
            "Based on a 20,000-applicant sample with the same mix as the full 404,800-row dataset.")

df = add_features(load_sample())

# ---- filters (one row) ---------------------------------------------------------
# 97.5% of salaries lie between ₹15K and ₹200K, so the slider stops are spaced
# densely there instead of evenly across 0-500K (where that band was cramped).
SALARY_STOPS = [0, 10, 15, 20, 25, 30, 35, 40, 50, 60, 70, 80, 100, 125, 150, 200, 300, 500]

section("Filters", "filter_alt")
f1, f2, f3, f4 = st.columns(4)
scen = f1.multiselect("EMI scenario", C.CATEGORY_VALUES["emi_scenario"])
emp = f2.multiselect("Employment type", C.CATEGORY_VALUES["employment_type"])
house = f3.multiselect("House type", C.CATEGORY_VALUES["house_type"])
sal = f4.select_slider("Monthly salary", options=SALARY_STOPS, value=(0, 500),
                       format_func=lambda k: f"₹{k}K")
sal_mask = df["monthly_salary"].between(sal[0] * 1000, sal[1] * 1000)   # both ends inclusive
f4.caption(f"{sal_mask.sum():,} of {len(df):,} applicants earn ₹{sal[0]}K–₹{sal[1]}K")
mask = sal_mask.copy()
for col, sel in [("emi_scenario", scen), ("employment_type", emp), ("house_type", house)]:
    if sel:
        mask &= df[col].isin(sel)
d = df[mask]
if d.empty:
    st.warning("No rows match these filters.")
    st.stop()

section("Summary of the filtered applicants", "monitoring")
tiles = [("Applicants", f"{len(d):,}", f"{len(d) / len(df):.0%} of the sample", "groups"),
         ("Eligible", f"{(d[C.CLF_TARGET] == 'Eligible').mean():.1%}", "approved outright", "verified"),
         ("Median salary", f"₹{d['monthly_salary'].median():,.0f}", "per month", "payments"),
         ("Median max EMI", f"₹{d[C.REG_TARGET].median():,.0f}", "safe monthly EMI", "shield")]
for col, (lab, val, sub, ic) in zip(st.columns(4), tiles):
    with col:
        kpi(lab, val, sub, icon=ic)
st.write("")

colors = STATUS
tab1, tab2, tab3, tab4 = st.tabs([":material/donut_large: Eligibility", ":material/trending_up: Financial drivers",
                                  ":material/grid_on: Correlations", ":material/table_view: Raw data"])

PAIR_H = 470   # both charts in a side-by-side pair share one height

with tab1:
    cat = st.pills("Break down the right-hand chart by", ["education", "employment_type", "company_type",
                   "house_type", "marital_status", "existing_loans", "gender"], default="education") or "education"
    a, b = st.columns(2)
    share = (d.groupby("emi_scenario")[C.CLF_TARGET].value_counts(normalize=True)
             .rename("share").reset_index())
    fig = px.bar(share, x="share", y="emi_scenario", color=C.CLF_TARGET, orientation="h",
                 color_discrete_map=colors, category_orders={C.CLF_TARGET: C.CLASS_ORDER},
                 title="Eligibility share by scenario", labels={"emi_scenario": "", "share": "share"})
    fig.update_layout(xaxis_tickformat=".0%", legend_title_text="", bargap=0.35, margin_t=115, height=PAIR_H)
    fig.update_traces(marker_line_color="white", marker_line_width=2)   # 2px surface gap between segments
    chart(fig, a)
    share2 = d.groupby(cat)[C.CLF_TARGET].value_counts(normalize=True).rename("share").reset_index()
    fig2 = px.bar(share2, x=cat, y="share", color=C.CLF_TARGET, color_discrete_map=colors,
                  category_orders={C.CLF_TARGET: C.CLASS_ORDER}, title=f"Eligibility by {cat}")
    fig2.update_layout(yaxis_tickformat=".0%", legend_title_text="", bargap=0.35, margin_t=115, height=PAIR_H)
    fig2.update_traces(marker_line_color="white", marker_line_width=2)
    chart(fig2, b)

with tab2:
    num_cols = ["monthly_salary", "credit_score", "disposable_income", "debt_to_income",
                "expense_to_income", "requested_emi_to_income", "bank_balance", "emergency_fund",
                "risk_score", C.REG_TARGET]
    x = st.pills("Variable for the left-hand box plot", num_cols, default="disposable_income") or "disposable_income"
    a, b = st.columns(2)
    lo, hi = d[x].quantile([0.01, 0.99])
    fig = px.box(d[d[x].between(lo, hi)], x=C.CLF_TARGET, y=x, color=C.CLF_TARGET,
                 color_discrete_map=colors, category_orders={C.CLF_TARGET: C.CLASS_ORDER},
                 title=f"{x} by eligibility (1st-99th pct)", points=False)
    fig.update_layout(showlegend=False, height=PAIR_H, margin_t=115)
    chart(fig, a)
    pts = d.sample(min(4000, len(d)), random_state=0)
    fig = px.scatter(pts, x="disposable_income", y=C.REG_TARGET, color=C.CLF_TARGET,
                     color_discrete_map=colors, opacity=0.5,
                     category_orders={C.CLF_TARGET: C.CLASS_ORDER},
                     title="Disposable income vs max monthly EMI",
                     hover_data=["monthly_salary", "credit_score", "emi_scenario"])
    fig.update_traces(marker_size=5)
    fig.update_layout(height=PAIR_H, margin_t=115, legend_title_text="")
    chart(fig, b)
    fig = px.histogram(d, x=C.REG_TARGET, nbins=80, color_discrete_sequence=[PRIMARY],
                       title="Distribution of max monthly EMI")
    fig.update_layout(height=380)
    chart(fig)

with tab3:
    cols = ["monthly_salary", "credit_score", "bank_balance", "emergency_fund", "current_emi_amount",
            "total_monthly_expenses", "disposable_income", "requested_amount", "requested_emi",
            "affordability_ratio", "years_of_employment", C.REG_TARGET]
    corr = d[cols].corr(method="spearman").round(2)
    fig = px.imshow(corr, text_auto=True, zmin=-1, zmax=1, aspect="auto",
                    color_continuous_scale=DIVERGING,
                    title="Spearman correlation")
    fig.update_layout(height=600)
    chart(fig)

with tab4:
    st.dataframe(d[C.RAW_FEATURES + [C.CLF_TARGET, C.REG_TARGET]].head(1000), width="stretch")
    st.download_button("Download filtered rows (CSV)", icon=":material/download:", data=
                       d[C.RAW_FEATURES + [C.CLF_TARGET, C.REG_TARGET]].to_csv(index=False),
                       file_name="emi_filtered.csv", mime="text/csv")

page_nav("views/explorer.py")
