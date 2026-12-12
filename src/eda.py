"""Step 2 - Exploratory Data Analysis.

Run:  python -m src.eda
Outputs: reports/figures/eda_*.png  and  reports/EDA_report.md
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd

from src import config as C
from src.feature_engineering import add_features
from src.viz_style import CATEGORICAL, DIVERGING, GRID, PRIMARY, STATUS, TEXT, TEXT_2

plt.rcParams.update({
    "axes.edgecolor": GRID, "axes.labelcolor": TEXT_2, "axes.titlecolor": TEXT,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "xtick.color": TEXT_2, "ytick.color": TEXT_2, "axes.spines.top": False,
    "axes.spines.right": False, "figure.dpi": 110, "font.size": 10,
})
FIG = C.FIGURES_DIR
CLASSES = C.CLASS_ORDER
insights: list[str] = []


def save(fig, name, rect=(0, 0, 1, 1)):
    fig.tight_layout(rect=rect)
    fig.savefig(FIG / f"eda_{name}.png", bbox_inches="tight")
    plt.close(fig)


def stacked_share(ax, table: pd.DataFrame, title: str):
    """Horizontal 100% stacked bar of eligibility share per group."""
    left = np.zeros(len(table))
    for cls in CLASSES:
        vals = table[cls].values * 100
        ax.barh(table.index.astype(str), vals, left=left, color=STATUS[cls], label=cls,
                edgecolor="white", linewidth=2, height=0.6)
        for i, (l, v) in enumerate(zip(left, vals)):
            if v >= 6:
                ax.text(l + v / 2, i, f"{v:.0f}%", ha="center", va="center", color="white", fontsize=8.5)
        left += vals
    ax.set_xlim(0, 100); ax.set_xlabel("% of applicants"); ax.set_title(title)
    ax.grid(axis="y", visible=False)


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    df = pd.read_parquet(C.PROCESSED_DIR / "clean_full.parquet")
    df = add_features(df)
    n = len(df)

    # 1 ---- Target distribution ------------------------------------------------
    counts = df[C.CLF_TARGET].value_counts().reindex(CLASSES)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
    axes[0].bar(counts.index, counts.values, color=[STATUS[c] for c in CLASSES], width=0.55)
    for i, v in enumerate(counts.values):
        axes[0].text(i, v, f"{v:,}\n({v / n:.1%})", ha="center", va="bottom", fontsize=9, color=TEXT)
    axes[0].set_title("EMI eligibility (classification target)")
    axes[0].set_ylabel("applicants"); axes[0].set_ylim(0, counts.max() * 1.2)
    axes[0].grid(axis="x", visible=False)
    axes[1].hist(df[C.REG_TARGET].clip(upper=50_000), bins=80, color=PRIMARY)
    axes[1].set_title("Max monthly EMI (regression target, clipped at 50K)")
    axes[1].set_xlabel("INR"); axes[1].set_ylabel("applicants")
    save(fig, "01_target_distribution")
    floor = (df[C.REG_TARGET] == 500).mean()
    insights.append(f"**Class imbalance:** {counts['Not_Eligible'] / n:.1%} Not_Eligible, "
                    f"{counts['Eligible'] / n:.1%} Eligible and only {counts['High_Risk'] / n:.1%} High_Risk. "
                    "Accuracy alone is misleading, so models are compared on macro-F1 too, and the splits are stratified.")
    insights.append(f"**Regression target:** median max EMI is INR {df[C.REG_TARGET].median():,.0f}; "
                    f"{floor:.1%} of applicants sit at the INR 500 floor (no real repayment capacity).")

    # 2 ---- Eligibility by scenario -------------------------------------------
    tab = pd.crosstab(df["emi_scenario"], df[C.CLF_TARGET], normalize="index")[CLASSES]
    tab = tab.sort_values("Eligible")
    fig, ax = plt.subplots(figsize=(10, 4))
    stacked_share(ax, tab, "Eligibility share by EMI scenario")
    ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.08), frameon=False)
    save(fig, "02_eligibility_by_scenario")
    insights.append(f"**Scenario matters:** {tab['Eligible'].idxmax()} has the highest approval share "
                    f"({tab['Eligible'].max():.1%}) while {tab['Eligible'].idxmin()} has the lowest "
                    f"({tab['Eligible'].min():.1%}) - bigger tickets (vehicle, personal loans) are rejected far more often.")

    # 3 ---- Key financial drivers by class (box plots) -------------------------
    cols = [("monthly_salary", "Monthly salary (INR)"), ("credit_score", "Credit score"),
            ("disposable_income", "Disposable income (INR)"), ("requested_emi_to_income", "Requested EMI / salary"),
            ("bank_balance", "Bank balance (INR)"), ("debt_to_income", "Existing EMI / salary")]
    fig, axes = plt.subplots(2, 3, figsize=(14, 7.5))
    for ax, (col, label) in zip(axes.ravel(), cols):
        data = [df.loc[df[C.CLF_TARGET] == c, col].dropna() for c in CLASSES]
        lo, hi = np.nanpercentile(df[col], [1, 99])
        bp = ax.boxplot([d.clip(lo, hi) for d in data], tick_labels=CLASSES, showfliers=False,
                        patch_artist=True, widths=0.5, medianprops={"color": "white", "linewidth": 2})
        for patch, c in zip(bp["boxes"], CLASSES):
            patch.set_facecolor(STATUS[c]); patch.set_edgecolor(STATUS[c])
        ax.set_title(label); ax.grid(axis="x", visible=False)
    fig.suptitle("Financial profile by eligibility class (1st-99th percentile)", fontweight="bold")
    save(fig, "03_drivers_by_class")
    med = df.groupby(C.CLF_TARGET)[["monthly_salary", "credit_score", "disposable_income",
                                    "requested_emi_to_income"]].median()
    insights.append("**Disposable income is the strongest separator:** median disposable income is "
                    f"INR {med.loc['Eligible', 'disposable_income']:,.0f} for Eligible vs "
                    f"INR {med.loc['Not_Eligible', 'disposable_income']:,.0f} for Not_Eligible. "
                    f"Median requested-EMI-to-salary ratio is {med.loc['Eligible', 'requested_emi_to_income']:.2f} (Eligible) "
                    f"vs {med.loc['Not_Eligible', 'requested_emi_to_income']:.2f} (Not_Eligible).")
    insights.append(f"**Credit score:** median {med.loc['Eligible', 'credit_score']:.0f} for Eligible vs "
                    f"{med.loc['Not_Eligible', 'credit_score']:.0f} for Not_Eligible - important, but much weaker than affordability.")

    # 4 ---- Approval rate vs credit score band and salary band ----------------
    df["credit_band"] = pd.cut(df["credit_score"], [299, 550, 650, 700, 750, 800, 850],
                               labels=["300-550", "551-650", "651-700", "701-750", "751-800", "801-850"])
    df["salary_band"] = pd.qcut(df["monthly_salary"], 6, precision=0)
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.2))
    for ax, band, title in [(axes[0], "credit_band", "Credit score band"),
                            (axes[1], "salary_band", "Monthly salary band (sextiles)")]:
        rate = df.groupby(band, observed=True)[C.CLF_TARGET].apply(lambda s: (s == "Eligible").mean() * 100)
        labels = [str(i) for i in rate.index]
        ax.bar(labels, rate.values, color=PRIMARY, width=0.6)
        for i, v in enumerate(rate.values):
            ax.text(i, v + 0.5, f"{v:.0f}%", ha="center", fontsize=9, color=TEXT)
        ax.set_title(f"Eligible rate by {title.lower()}"); ax.set_ylabel("% Eligible")
        ax.tick_params(axis="x", rotation=20); ax.grid(axis="x", visible=False)
    save(fig, "04_approval_rate_bands")
    sal_rate = df.groupby("salary_band", observed=True)[C.CLF_TARGET].apply(lambda s: (s == "Eligible").mean())
    insights.append(f"**Income gradient:** the Eligible rate rises from {sal_rate.iloc[0]:.1%} in the lowest "
                    f"salary sextile to {sal_rate.iloc[-1]:.1%} in the highest.")

    # 5 ---- Correlation heatmap -------------------------------------------------
    num = ["monthly_salary", "credit_score", "bank_balance", "emergency_fund", "current_emi_amount",
           "total_monthly_expenses", "disposable_income", "requested_amount", "requested_tenure",
           "requested_emi", "debt_to_income", "affordability_ratio", "years_of_employment", "age",
           "dependents", C.REG_TARGET]
    tmp = df[num].copy()
    tmp["is_eligible"] = (df[C.CLF_TARGET] == "Eligible").astype(int)
    corr = tmp.corr(method="spearman")
    cmap = LinearSegmentedColormap.from_list("div", DIVERGING)
    fig, ax = plt.subplots(figsize=(11, 9))
    im = ax.imshow(corr.values, cmap=cmap, vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr)), corr.columns, rotation=60, ha="right")
    ax.set_yticks(range(len(corr)), corr.columns)
    for i in range(len(corr)):
        for j in range(len(corr)):
            v = corr.values[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7,
                    color="white" if abs(v) > 0.6 else TEXT)
    ax.grid(False); fig.colorbar(im, ax=ax, shrink=0.8, label="Spearman correlation")
    ax.set_title("Correlation between financial variables and the targets")
    save(fig, "05_correlation_heatmap")
    top = corr[C.REG_TARGET].drop([C.REG_TARGET]).abs().sort_values(ascending=False).head(4)
    insights.append("**Strongest (Spearman) correlates of max monthly EMI:** "
                    + ", ".join(f"{k} ({corr.loc[k, C.REG_TARGET]:+.2f})" for k in top.index) + ".")

    # 6 ---- Demographics --------------------------------------------------------
    fig, axes = plt.subplots(2, 3, figsize=(15, 7))
    for ax, col in zip(axes.ravel(), ["education", "employment_type", "company_type",
                                       "house_type", "marital_status", "existing_loans"]):
        t = pd.crosstab(df[col], df[C.CLF_TARGET], normalize="index")[CLASSES].sort_values("Eligible")
        stacked_share(ax, t, col.replace("_", " ").title())
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    save(fig, "06_demographics", rect=(0, 0, 1, 0.94))
    loans = pd.crosstab(df["existing_loans"], df[C.CLF_TARGET], normalize="index")
    house = pd.crosstab(df["house_type"], df[C.CLF_TARGET], normalize="index")
    insights.append(f"**Existing loans:** applicants with an existing loan are Eligible {loans.loc['Yes', 'Eligible']:.1%} "
                    f"of the time vs {loans.loc['No', 'Eligible']:.1%} without one.")
    insights.append(f"**Housing:** renters are Eligible {house.loc['Rented', 'Eligible']:.1%} of the time vs "
                    f"{house.loc['Own', 'Eligible']:.1%} for owners - rent eats into disposable income.")

    # 7 ---- Requested amount vs scenario ---------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.2))
    scen = C.CATEGORY_VALUES["emi_scenario"]
    axes[0].boxplot([df.loc[df.emi_scenario == s, "requested_amount"] / 1000 for s in scen],
                    tick_labels=[s.replace(" EMI", "") for s in scen], showfliers=False, patch_artist=True,
                    boxprops={"facecolor": PRIMARY, "edgecolor": PRIMARY},
                    medianprops={"color": "white", "linewidth": 2})
    axes[0].set_title("Requested amount by scenario"); axes[0].set_ylabel("INR thousands")
    axes[0].tick_params(axis="x", rotation=15)
    mean_emi = df.groupby("emi_scenario")[C.REG_TARGET].mean().reindex(scen)
    axes[1].bar([s.replace(" EMI", "") for s in scen], mean_emi.values, color=PRIMARY, width=0.6)
    for i, v in enumerate(mean_emi.values):
        axes[1].text(i, v + 80, f"{v:,.0f}", ha="center", fontsize=9, color=TEXT)
    axes[1].set_title("Average max monthly EMI by scenario"); axes[1].set_ylabel("INR")
    axes[1].tick_params(axis="x", rotation=15); axes[1].grid(axis="x", visible=False)
    save(fig, "07_scenario_amounts")

    # ---- Summary stats + report ----------------------------------------------
    stats = df[C.NUMERIC_RAW + [C.REG_TARGET]].describe().T.round(1)
    stats.to_csv(C.REPORTS_DIR / "eda_summary_statistics.csv")
    by_class = df.groupby(C.CLF_TARGET)[["monthly_salary", "credit_score", "disposable_income",
                                         "debt_to_income", "requested_emi", C.REG_TARGET]].median().round(2)
    figs = sorted(p.name for p in FIG.glob("eda_*.png"))
    md = ["# Exploratory Data Analysis Report", "",
          f"Dataset after cleaning: **{n:,} applicants**, 22 input variables, 2 targets.", "",
          "## Key business insights", ""] + [f"{i}. {s}" for i, s in enumerate(insights, 1)] + [
          "", "## Median profile per eligibility class", "", by_class.to_markdown(), "",
          "## Figures", ""] + [f"![{f}](figures/{f})" for f in figs] + [
          "", "## Recommendations for lenders", "",
          "- Base decisions on **affordability** (disposable income vs requested EMI) first, credit score second.",
          "- For Vehicle and Personal loans, offer **longer tenures or smaller amounts** - they fail mostly on EMI size.",
          "- Treat **High_Risk** as a pricing band (higher rate / co-applicant), not a rejection.",
          "- Applicants with existing EMIs need debt-to-income checks before new credit.",
          "", "Full summary statistics: `reports/eda_summary_statistics.csv`."]
    (C.REPORTS_DIR / "EDA_report.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(insights))
    print("Saved", len(figs), "figures and reports/EDA_report.md")


if __name__ == "__main__":
    main()
