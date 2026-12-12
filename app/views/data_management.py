"""Administrative CRUD interface for applicant records + batch scoring."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))  # find app_utils
from app_utils import C, how_it_works, kpi, models_available, page_header, page_nav, page_setup

import pandas as pd
import streamlit as st

from src import database as db

page_setup()
page_header("views/data_management.py", "Data Management",
            "Manage saved loan applications: <b>read</b> them with filters, <b>create</b> new ones, "
            "<b>update</b> or <b>delete</b> a record by its ID, or upload a CSV to <b>batch-predict</b> many applicants at once. "
            "The <b>How it works</b> panel explains how the whole platform works.")

db.init_db()
V = C.CATEGORY_VALUES
with st.container(key="split"):          # stacks into one column on tablets & phones
    main, side = st.columns([3, 1.05], gap="large")
with side:
    how_it_works()

def record_form(prefix: str, defaults: dict | None = None) -> dict:
    d = defaults or {}

    def idx(col):
        return V[col].index(d[col]) if d.get(col) in V[col] else 0

    def num(col, default):
        v = d.get(col)
        return float(v) if v is not None and not pd.isna(v) else float(default)

    out = {}
    cols = st.columns(4)
    for i, col in enumerate(C.CATEGORICAL_RAW):
        out[col] = cols[i % 4].selectbox(col, V[col], index=idx(col), key=f"{prefix}_{col}")
    defaults_num = {"age": 35, "monthly_salary": 50000, "years_of_employment": 5, "monthly_rent": 0,
                    "family_size": 3, "dependents": 1, "school_fees": 0, "college_fees": 0,
                    "travel_expenses": 3000, "groceries_utilities": 10000, "other_monthly_expenses": 4000,
                    "current_emi_amount": 0, "credit_score": 700, "bank_balance": 150000,
                    "emergency_fund": 50000, "requested_amount": 200000, "requested_tenure": 24}
    cols = st.columns(4)
    for i, col in enumerate(C.NUMERIC_RAW):
        out[col] = cols[i % 4].number_input(col, value=num(col, defaults_num[col]), min_value=0.0,
                                            key=f"{prefix}_{col}")
    cols = st.columns(2)
    out[C.CLF_TARGET] = cols[0].selectbox(C.CLF_TARGET, C.CLASS_ORDER,
                                          index=C.CLASS_ORDER.index(d[C.CLF_TARGET]) if d.get(C.CLF_TARGET) in C.CLASS_ORDER else 0,
                                          key=f"{prefix}_target")
    out[C.REG_TARGET] = cols[1].number_input(C.REG_TARGET, value=num(C.REG_TARGET, 500), min_value=0.0,
                                             key=f"{prefix}_reg")
    return out


with main:
    st.caption("Stored in a local SQLite database (`data/emi_records.db`), seeded with 5,000 sample applications. "
               "On Streamlit Cloud the file resets when the app restarts.")
    with st.container(key="eq_stats"):
        c1, c2 = st.columns([1, 2.2])
    with c1:
        kpi("Records in database", f"{db.count():,}", "SQLite · data/emi_records.db", icon="database")
    c2.dataframe(db.stats(), hide_index=True, width="stretch")
    t_read, t_create, t_update, t_delete, t_batch = st.tabs(
        [":material/visibility: Read", ":material/add_circle: Create", ":material/edit: Update",
         ":material/delete: Delete", ":material/upload_file: Batch predict"])

    with t_read:
        f1, f2, f3, f4 = st.columns(4)
        scen = f1.selectbox("Scenario", ["All"] + V["emi_scenario"])
        elig = f2.selectbox("Eligibility", ["All"] + C.CLASS_ORDER)
        limit = f3.number_input("Rows", 10, 5000, 100, step=10)
        page = f4.number_input("Page", 1, 10_000, 1)
        data = db.read(limit=int(limit), offset=int((page - 1) * limit),
                       filters={"emi_scenario": scen, C.CLF_TARGET: elig})
        st.dataframe(data, hide_index=True, width="stretch")

    with t_create:
        with st.form("create_form"):
            rec = record_form("c")
            if st.form_submit_button("Create record", icon=":material/add:", type="primary"):
                if rec["dependents"] >= rec["family_size"]:
                    st.error("Dependents must be fewer than family size.")
                else:
                    new_id = db.create(rec, source="manual")
                    st.success(f"Created record #{new_id}")

    with t_update:
        rid = st.number_input("Record ID to edit", min_value=1, step=1, key="upd_id")
        current = db.get(int(rid))
        if current is None:
            st.info("No record with that ID.")
        else:
            with st.form("update_form"):
                changes = record_form(f"u{int(rid)}", current)   # key per record: fields reload when the ID changes
                if st.form_submit_button("Save changes", icon=":material/save:", type="primary"):
                    st.success("Updated." if db.update(int(rid), changes) else "Nothing changed.")

    with t_delete:
        rid = st.number_input("Record ID to delete", min_value=1, step=1, key="del_id")
        rec = db.get(int(rid))
        if rec is None:
            st.info("No record with that ID.")
        else:
            st.json({k: rec[k] for k in ["id", "age", "monthly_salary", "emi_scenario", "requested_amount",
                                         C.CLF_TARGET, "source", "created_at"]})
            confirm = st.checkbox(f"I understand record #{int(rid)} will be permanently deleted")
            if st.button("Delete", icon=":material/delete_forever:", type="primary", disabled=not confirm):
                db.delete(int(rid))
                st.success(f"Deleted record #{int(rid)}")

    with t_batch:
        st.write("Upload a CSV with the 25 input columns to score many applicants at once.")
        st.download_button("Download a template (5 sample rows)", icon=":material/download:", data=
                           db.read(limit=5)[C.RAW_FEATURES].to_csv(index=False),
                           file_name="template.csv", mime="text/csv")
        up = st.file_uploader("CSV file", type="csv")
        if up is not None:
            if not models_available():
                st.error("Models are not available.")
            else:
                from src.predict import predict
                batch = pd.read_csv(up)
                missing = [c for c in C.RAW_FEATURES if c not in batch.columns]
                if missing:
                    st.error(f"Missing columns: {missing}")
                else:
                    out = pd.concat([batch, predict(batch)], axis=1)
                    st.dataframe(out, width="stretch")
                    st.download_button("Download predictions", icon=":material/download:", data=out.to_csv(index=False), file_name="predictions.csv",
                                       mime="text/csv")
                    if st.button(f"Save {len(out)} scored rows to the database", icon=":material/save:"):
                        for _, r in out.iterrows():
                            db.create({**r.to_dict(), C.CLF_TARGET: r["predicted_eligibility"],
                                       C.REG_TARGET: r["predicted_max_emi"]}, source="batch")
                        st.success("Saved.")

page_nav("views/data_management.py")
