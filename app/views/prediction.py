"""Real-time EMI eligibility + max EMI prediction - updates live as inputs change."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # find app_utils
from app_utils import (chart, CARD, C, INK, NEUTRAL, PRIMARY, STATUS, STATUS_LABEL, TEXT_2, inr, kpi, models_available,
                       page_header, page_nav, page_setup, section, verdict)

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

page_setup()
page_header("views/prediction.py", "Predict your EMI",
            "Fill in your details: income, household, monthly expenses, credit and the loan you want. "
            "Your eligibility, the maximum EMI you can safely afford and a recommendation appear in <b>Your result</b> "
            "<b>instantly</b>, with no submit button. Not sure where to start? Load a sample applicant.")

if not models_available():
    st.error("Models not found. Run `python -m src.train_models` first.")
    st.stop()

from src.predict import emi_for, financial_snapshot, max_loan_for, predict  # noqa: E402
from src import database as db  # noqa: E402

V = C.CATEGORY_VALUES

# ---- sample applicants (presets) ------------------------------------------------
BASE = dict(age=35, gender="Male", marital_status="Married", education="Graduate", monthly_salary=60000,
            employment_type="Private", years_of_employment=5.0, company_type="Large Indian",
            house_type="Own", monthly_rent=0, family_size=3, dependents=1, school_fees=0, college_fees=0,
            travel_expenses=4000, groceries_utilities=12000, other_monthly_expenses=5000,
            existing_loans="No", current_emi_amount=0, credit_score=720, bank_balance=200000,
            emergency_fund=80000, emi_scenario="Home Appliances EMI", requested_amount=150000,
            requested_tenure=24, rate=12.0)
PRESETS = {   # button label -> (Material icon, values)
    "Stable professional": (":material/workspace_premium:", dict(BASE, age=38, education="Professional", monthly_salary=120000,
                                   employment_type="Government", years_of_employment=12.0, company_type="MNC",
                                   credit_score=790, bank_balance=650000, emergency_fund=300000,
                                   emi_scenario="Vehicle EMI", requested_amount=600000, requested_tenure=48)),
    "Stretched renter": (":material/apartment:", dict(BASE, monthly_salary=55000, house_type="Rented", monthly_rent=15000,
                               existing_loans="Yes", current_emi_amount=6000, groceries_utilities=14000,
                               credit_score=690, bank_balance=120000, emergency_fund=30000,
                               emi_scenario="Personal Loan EMI", requested_amount=100000, requested_tenure=36)),
    "Over-leveraged": (":material/trending_down:", dict(BASE, monthly_salary=32000, house_type="Rented", monthly_rent=10000,
                             existing_loans="Yes", current_emi_amount=8000, family_size=5, dependents=3,
                             school_fees=6000, credit_score=620, bank_balance=40000, emergency_fund=10000,
                             emi_scenario="Vehicle EMI", requested_amount=900000, requested_tenure=36)),
}
for k, v in BASE.items():
    st.session_state.setdefault(k, v)

section("Try a sample applicant", "group")
pc = st.columns(len(PRESETS) + 1)
def _apply(values: dict):
    st.session_state.update(values)


for col, (name, (ic, values)) in zip(pc, PRESETS.items()):
    col.button(name, icon=ic, width="stretch", on_click=_apply, args=(values,))
pc[-1].button("Reset", icon=":material/restart_alt:", width="stretch", on_click=_apply, args=(BASE,))

with st.container(key="split"):          # stacks into one column on tablets & phones
    left, right = st.columns([1, 1.3], gap="large")

# ---- inputs ----------------------------------------------------------------------
with left:
    section("① Your details", "edit_note")
    t1, t2, t3, t4, t5 = st.tabs([":material/person: Personal", ":material/home: Household",
                                  ":material/receipt_long: Expenses", ":material/credit_card: Credit",
                                  ":material/flag: Loan"])
    with t1:
        a, b = st.columns(2)
        a.number_input("Age", 18, 75, key="age")
        b.selectbox("Gender", V["gender"], key="gender")
        a.selectbox("Marital status", V["marital_status"], key="marital_status")
        b.selectbox("Education", V["education"], key="education")
        a.number_input("Monthly salary (₹)", 1000, 1_000_000, step=1000, key="monthly_salary",
                       help="Gross monthly income before deductions.")
        b.selectbox("Employment type", V["employment_type"], key="employment_type")
        a.number_input("Years of employment", 0.0, 45.0, step=0.5, key="years_of_employment",
                       help="Years in your current job / business.")
        b.selectbox("Company type", V["company_type"], key="company_type")
    with t2:
        a, b = st.columns(2)
        a.selectbox("House type", V["house_type"], key="house_type")
        b.number_input("Monthly rent (₹)", 0, 500_000, step=500, key="monthly_rent",
                       disabled=st.session_state["house_type"] != "Rented")
        a.number_input("Family size", 1, 15, key="family_size")
        b.number_input("Dependents", 0, 14, key="dependents", help="People who rely on your income (must be fewer than family size).")
    with t3:
        a, b = st.columns(2)
        a.number_input("School fees (₹/month)", 0, 200_000, step=500, key="school_fees")
        b.number_input("College fees (₹/month)", 0, 200_000, step=500, key="college_fees")
        a.number_input("Travel (₹/month)", 0, 200_000, step=500, key="travel_expenses")
        b.number_input("Groceries & utilities (₹/month)", 0, 300_000, step=500, key="groceries_utilities")
        a.number_input("Other expenses (₹/month)", 0, 300_000, step=500, key="other_monthly_expenses")
    with t4:
        a, b = st.columns(2)
        a.selectbox("Existing loans", V["existing_loans"], key="existing_loans")
        b.number_input("Current EMI (₹/month)", 0, 500_000, step=500, key="current_emi_amount",
                       help="Total of all EMIs you already pay each month.")
        st.slider("Credit score", 300, 850, key="credit_score", help="CIBIL-style score: 750+ is excellent, below 650 is weak.")
        a.number_input("Bank balance (₹)", 0, 50_000_000, step=5000, key="bank_balance",
                       help="Money currently in your savings / current accounts.")
        b.number_input("Emergency fund (₹)", 0, 50_000_000, step=5000, key="emergency_fund",
                       help="Savings kept aside for emergencies (FDs, liquid funds).")
    with t5:
        st.selectbox("EMI scenario", V["emi_scenario"], key="emi_scenario")
        lim = C.SCENARIO_LIMITS[st.session_state["emi_scenario"]]
        st.number_input(f"Requested amount (₹) · typical {lim['amount'][0]:,} – {lim['amount'][1]:,}",
                        1000, 5_000_000, step=5000, key="requested_amount")
        st.slider(f"Tenure (months) · typical {lim['tenure'][0]} – {lim['tenure'][1]}", 1, 120,
                  key="requested_tenure")
        st.slider("Assumed interest rate (% p.a.) for EMI maths", 0.0, 30.0, step=0.5, key="rate",
                  help="Only used to convert the loan amount into a monthly EMI; it does not change the model.")

s = st.session_state
rent = s["monthly_rent"] if s["house_type"] == "Rented" else 0
record = pd.DataFrame([{k: (rent if k == "monthly_rent" else s[k]) for k in C.RAW_FEATURES}])
rate = s["rate"] / 100

# ---- validation feedback ------------------------------------------------------------
issues = []
if s["dependents"] >= s["family_size"]:
    issues.append("Dependents should be fewer than family size.")
if s["existing_loans"] == "No" and s["current_emi_amount"] > 0:
    issues.append("Current EMI is above 0 but *Existing loans* is No.")
if not lim["amount"][0] <= s["requested_amount"] <= lim["amount"][1]:
    issues.append(f"Requested amount is outside the usual range for {s['emi_scenario']}.")
if not lim["tenure"][0] <= s["requested_tenure"] <= lim["tenure"][1]:
    issues.append(f"Tenure is outside the usual range for {s['emi_scenario']}.")

# ---- prediction ---------------------------------------------------------------------
try:
    res = predict(record).iloc[0]
    snap = financial_snapshot(record)
except Exception as exc:
    right.error(f"Prediction failed: {exc}")
    st.stop()

label = res["predicted_eligibility"]
max_emi = float(res["predicted_max_emi"])
req_emi = emi_for(s["requested_amount"], int(s["requested_tenure"]), rate)
affordable = max_loan_for(max_emi, int(s["requested_tenure"]), rate)

# ---- left column, under the form: recommendation + financial health ----------------
# (fills the space below the inputs so both columns end at a similar height)
with left:
    section("Recommendation & financial health", "health_and_safety")
    if label == "Eligible":
        st.success(f"Approve. The applicant can comfortably service up to **{inr(max_emi)}/month**; "
                   f"the requested loan needs {inr(req_emi)}.")
    elif label == "High_Risk":
        st.warning(f"Marginal case. Approve only with risk-based pricing, a co-applicant or a smaller amount: "
                   f"about **{inr(affordable)}** over {s['requested_tenure']} months fits the safe EMI.")
    else:
        st.error(f"Not recommended as requested. About **{inr(affordable)}** over {s['requested_tenure']} "
                 f"months would fit the safe EMI of {inr(max_emi)}.")
    ef = snap["emergency_fund_months"]
    tiles = [("Disposable income", inr(snap["disposable_income"]), "after expenses & EMIs", "wallet"),
             ("Debt-to-income", f"{snap['debt_to_income']:.0%}", "existing EMI / salary", "balance"),
             ("Expense ratio", f"{snap['expense_to_income']:.0%}", "expenses / salary", "pie_chart"),
             ("Emergency cover", f"{ef:.1f} mo" if ef else "-", "months of obligations", "health_and_safety")]
    for row in (tiles[:2], tiles[2:]):            # 2 x 2 grid: equal tiles, no squeezed labels
        for col, (lab, val, sub, ic) in zip(st.columns(2), row):
            with col:
                kpi(lab, val, sub, small=True, icon=ic)

with right:
    section("② Your result", "insights")
    for msg in issues:
        st.warning(msg, icon=":material/warning:")
    with st.container(key="eq_top"):     # verdict card stretches to the gauge's height
        top_l, top_r = st.columns([1.15, 1])
    with top_l:
        verdict(label, res["confidence"])
    with top_r:
        risk = snap["risk_score"] or 0
        g = go.Figure(go.Indicator(
            mode="gauge+number", value=risk * 100, number=dict(suffix=" / 100", font_size=26),
            title=dict(text="Composite risk score", font_size=14, font_color=TEXT_2),
            gauge=dict(axis=dict(range=[0, 100], tickcolor=TEXT_2), bar=dict(color=INK, thickness=0.28),
                       bgcolor="rgba(0,0,0,0)", borderwidth=0,
                       steps=[dict(range=[0, 35], color="rgba(10,172,35,.22)"), dict(range=[35, 55], color="rgba(241,138,89,.26)"),
                              dict(range=[55, 100], color="rgba(220,60,61,.22)")])))
        g.update_layout(height=210, margin=dict(l=35, r=35, t=45, b=22))
        chart(g)
    diff = max_emi - req_emi
    k1, k2, k3 = st.columns(3)
    with k1:
        kpi("Max safe EMI", inr(max_emi), "AI estimate (regressor)", small=True, icon="shield")
    with k2:
        kpi("Requested EMI", inr(req_emi), f"{s['rate']:.1f}% p.a. · {s['requested_tenure']} months", small=True, icon="request_quote")
    with k3:
        kpi("Headroom" if diff >= 0 else "Over the limit", inr(abs(diff)),
            "▲ fits within safe EMI" if diff >= 0 else "▼ exceeds safe EMI", small=True,
            tone="good" if diff >= 0 else "bad", icon="savings" if diff >= 0 else "money_off")
    st.write("")

    tab_a, tab_b, tab_c = st.tabs([":material/gavel: Decision", ":material/account_balance_wallet: Monthly budget",
                                   ":material/tune: What-if tenure"])
    with tab_a:
        probs = {c: res[f"prob_{c}"] for c in C.CLASS_ORDER}
        fig = go.Figure(go.Bar(
            x=list(probs.values()), y=[STATUS_LABEL[c] for c in probs], orientation="h",
            marker=dict(color=[STATUS[c] for c in probs], cornerradius=4),
            text=[f"{v:.1%}" for v in probs.values()], textposition="outside",
            hovertemplate="%{y}: %{x:.1%}<extra></extra>"))
        fig.update_layout(title="Class probabilities", xaxis=dict(tickformat=".0%", range=[0, 1.2]),
                          height=260, yaxis=dict(autorange="reversed"), margin=dict(t=40))
        chart(fig)

    with tab_b:
        exp_total = snap["total_monthly_expenses"]
        surplus = s["monthly_salary"] - exp_total - s["current_emi_amount"] - req_emi
        fig = go.Figure(go.Waterfall(
            orientation="v", measure=["relative", "relative", "relative", "relative", "total"],   # salary as a gold rise
            x=["Salary", "Living expenses", "Existing EMI", "Requested EMI", "Left over"],
            y=[s["monthly_salary"], -exp_total, -s["current_emi_amount"], -req_emi, 0],
            text=[inr(s["monthly_salary"]), "−" + inr(exp_total), "−" + inr(s["current_emi_amount"]), "−" + inr(req_emi),
                  ("−" if surplus < 0 else "") + inr(abs(surplus))],
            textposition="outside",
            increasing=dict(marker=dict(color=PRIMARY)), decreasing=dict(marker=dict(color=NEUTRAL)),
            totals=dict(marker=dict(color=STATUS["Eligible"] if surplus >= 0 else STATUS["Not_Eligible"])),
            connector=dict(line=dict(color="#c2c2c2")),
            hovertemplate="%{x}: %{text}<extra></extra>"))
        fig.update_layout(title="Where the monthly salary goes (if the loan is approved)", height=380,
                          yaxis_tickprefix="₹", yaxis_tickformat=",.0f", showlegend=False)
        chart(fig)
        st.caption("Left over = salary − living expenses − existing EMI − requested EMI. "
                   "Green means there is money left each month, red means a shortfall.")

    with tab_c:
        lo, hi = lim["tenure"]
        grid = np.unique(np.linspace(lo, max(hi, int(s["requested_tenure"])), 14).astype(int))
        batch = pd.concat([record] * len(grid), ignore_index=True)
        batch["requested_tenure"] = grid
        out = predict(batch)
        emis = [emi_for(s["requested_amount"], int(t), rate) for t in grid]
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=grid, y=out["predicted_max_emi"], name="Max safe EMI", mode="lines",
                                 line=dict(color=PRIMARY, width=2, dash="dash"),
                                 hovertemplate="%{x} months · safe EMI ₹%{y:,.0f}<extra></extra>"))
        fig.add_trace(go.Scatter(x=grid, y=emis, name="EMI of requested loan", mode="lines+markers",
                                 line=dict(color=TEXT_2, width=2),
                                 marker=dict(size=11, color=[STATUS[c] for c in out["predicted_eligibility"]],
                                             line=dict(color=CARD, width=2)),
                                 customdata=out["predicted_eligibility"].str.replace("_", " "),
                                 hovertemplate="%{x} months · EMI ₹%{y:,.0f}<br>Model says: %{customdata}<extra></extra>"))
        fig.update_layout(title="How tenure changes the EMI and the model's verdict", height=380,
                          xaxis_title="tenure (months)", yaxis_tickprefix="₹", yaxis_tickformat=",.0f")
        chart(fig)
        ok = [int(t) for t, c in zip(grid, out["predicted_eligibility"]) if c == "Eligible"]
        st.caption("Marker colour = the model's verdict at that tenure: green Eligible, orange High Risk, red Not Eligible.")
        if ok:
            st.info(f"Shortest tenure the model rates **Eligible**: **{min(ok)} months** "
                    f"(EMI {inr(emi_for(s['requested_amount'], min(ok), rate))}).")
        else:
            st.info("No tenure in the usual range makes this request Eligible; reduce the amount instead "
                    f"(about {inr(affordable)} fits at {s['requested_tenure']} months).")

    if st.button("Save this application to the database", icon=":material/save:", width="stretch"):
        db.init_db()
        new_id = db.create({**record.iloc[0].to_dict(), C.CLF_TARGET: label, C.REG_TARGET: round(max_emi, 2)},
                           source="prediction")
        st.toast(f"Saved as record #{new_id}", icon=":material/check_circle:")

page_nav("views/prediction.py")
