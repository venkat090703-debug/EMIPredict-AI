"""End-to-end interaction test of every page: navigation, presets, filters, CRUD.

Run from the project root:  python tests/e2e_test.py
(It writes to data/emi_records.db: one saved application, then a record it creates, edits and deletes.)
"""
import sys, sqlite3, pathlib
from streamlit.testing.v1 import AppTest
ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
APP = str(ROOT / "app/Home.py")
fails = []
def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond: fails.append(msg)
def ok(at, where):
    errs = [e for e in at.error if "Not recommended" not in e.value]   # the app's own red recommendation box
    check(not at.exception and not errs, f"{where}: no exceptions/errors " + (str([e.value for e in at.exception]) if at.exception else "") + (str([e.value for e in errs]) if errs else ""))
def md(at): return " ".join(m.value for m in at.markdown)

at = AppTest.from_file(APP, default_timeout=180).run()
ok(at, "home")
check([b.label for b in at.button] == ["EMI Prediction", "Data Explorer", "Model Performance", "Data Management"], "home buttons in order")
for label, marker in [("EMI Prediction", "Predict your EMI"), ("Data Explorer", "Data Explorer"),
                      ("Model Performance", "Model Performance"), ("Data Management", "Data Management")]:
    at = AppTest.from_file(APP, default_timeout=180).run()
    next(b for b in at.button if b.label == label).click().run()
    check(marker in md(at) and "page-hero" in md(at), f"home button '{label}' opens its page"); ok(at, label)

# ---------------- prediction ----------------
at = AppTest.from_file(APP, default_timeout=180).run(); at.switch_page("views/prediction.py").run(); ok(at, "prediction")
expect = {"Stable professional": "Eligible", "Stretched renter": "High Risk", "Over-leveraged": "Not Eligible"}
for name in ["Stable professional", "Stretched renter", "Over-leveraged", "Reset"]:
    next(b for b in at.button if b.label == name).click().run(); ok(at, f"preset {name}")
    v = [m.value for m in at.markdown if 'class="verdict"' in m.value][0]
    title = v.split('class="title">')[1].split("<")[0]
    print(f"     {name} -> {title}")
    if name in expect: check(title == expect[name], f"preset {name} gives {expect[name]}")
at.number_input(key="monthly_salary").set_value(20000).run(); ok(at, "salary change")
v = [m.value for m in at.markdown if 'class="verdict"' in m.value][0]
check("Eligible</div>" not in v or "Not Eligible" in v or "High Risk" in v, "salary 20K is no longer plain Eligible")
at.selectbox(key="house_type").set_value("Rented").run(); ok(at, "house type change")
db = ROOT / "data/emi_records.db"
before = sqlite3.connect(db).execute("select count(*) from applications").fetchone()[0] if db.exists() else 0
next(b for b in at.button if "Save this application" in b.label).click().run(); ok(at, "save application")
after = sqlite3.connect(db).execute("select count(*) from applications").fetchone()[0]
check(after == before + 1, f"save adds one DB row ({before} -> {after})")

# ---------------- explorer ----------------
at.switch_page("views/explorer.py").run(); ok(at, "explorer")
kp = lambda: [m.value for m in at.markdown if 'class="kpi' in m.value]
check("20,000" in kp()[0], "explorer: 20,000 applicants unfiltered")
at.multiselect[0].set_value(["Vehicle EMI"]).run(); ok(at, "explorer scenario filter")
check("20,000" not in kp()[0], "scenario filter reduces applicants")
at.select_slider[0].set_value((50, 100)).run(); ok(at, "explorer salary slider")
check(any("of 20,000 applicants earn ₹50K–₹100K" in c.value for c in at.caption), "salary caption updates")
check(len([e for e in at.get("plotly_chart")]) >= 5, f"explorer charts rendered ({len(at.get('plotly_chart'))})")

# ---------------- performance ----------------
at.switch_page("views/performance.py").run(); ok(at, "performance")
check(len(at.get("plotly_chart")) >= 4, f"performance charts rendered ({len(at.get('plotly_chart'))})")
check(any("MLflow tracking data is only available" in i.value for i in at.info) or len(at.get("radio")) > 0,
      "MLflow tab: graceful message without mlflow (cloud) or live runs (local)")

# ---------------- data management CRUD ----------------
at.switch_page("views/data_management.py").run(); ok(at, "data management")
n0 = sqlite3.connect(db).execute("select count(*) from applications").fetchone()[0]
create_btn = next(b for b in at.button if b.label == "Create record")
create_btn.click().run(); ok(at, "create record")
n1 = sqlite3.connect(db).execute("select count(*) from applications").fetchone()[0]
check(n1 == n0 + 1, f"create adds one row ({n0} -> {n1})")
new_id = sqlite3.connect(db).execute("select max(id) from applications").fetchone()[0]
at.number_input(key="upd_id").set_value(new_id).run()
at.number_input(key=f"u{new_id}_age").set_value(41.0)
next(b for b in at.button if b.label == "Save changes").click().run(); ok(at, "update record")
check(sqlite3.connect(db).execute("select age from applications where id=?", (new_id,)).fetchone()[0] == 41, "update changed age to 41")
at.number_input(key="del_id").set_value(new_id).run()
at.checkbox[0].check().run()
next(b for b in at.button if b.label == "Delete").click().run(); ok(at, "delete record")
check(sqlite3.connect(db).execute("select count(*) from applications where id=?", (new_id,)).fetchone()[0] == 0, "delete removed the row")

# ---------------- navigation chain ----------------
at.switch_page("views/prediction.py").run()
seen = []
for _ in range(4):
    at.button(key="nav_next").click().run()
    h = [m.value for m in at.markdown if "<h1>" in m.value]
    seen.append(h[0].split("<h1>")[1].split("<")[0] if h else "?:" + str(list(at.exception)))
check(seen == ["Data Explorer", "Model Performance", "Data Management", "EMIPredict AI"], f"Next chain: {seen}")

print("\nRESULT:", "ALL PASSED" if not fails else f"{len(fails)} FAILED: {fails}")
