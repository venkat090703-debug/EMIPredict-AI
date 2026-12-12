# Exploratory Data Analysis Report

Dataset after cleaning: **404,800 applicants**, 22 input variables, 2 targets.

## Key business insights

1. **Class imbalance:** 77.3% Not_Eligible, 18.4% Eligible and only 4.3% High_Risk. Accuracy alone is misleading, so models are compared on macro-F1 too, and the splits are stratified.
2. **Regression target:** median max EMI is INR 4,211; 26.4% of applicants sit at the INR 500 floor (no real repayment capacity).
3. **Scenario matters:** E-commerce Shopping EMI has the highest approval share (26.3%) while Vehicle EMI has the lowest (10.6%) - bigger tickets (vehicle, personal loans) are rejected far more often.
4. **Disposable income is the strongest separator:** median disposable income is INR 28,900 for Eligible vs INR 6,500 for Not_Eligible. Median requested-EMI-to-salary ratio is 0.06 (Eligible) vs 0.28 (Not_Eligible).
5. **Credit score:** median 726 for Eligible vs 694 for Not_Eligible - important, but much weaker than affordability.
6. **Income gradient:** the Eligible rate rises from 4.6% in the lowest salary sextile to 40.2% in the highest.
7. **Strongest (Spearman) correlates of max monthly EMI:** disposable_income (+0.93), affordability_ratio (-0.81), is_eligible (+0.52), monthly_salary (+0.50).
8. **Existing loans:** applicants with an existing loan are Eligible 7.3% of the time vs 25.8% without one.
9. **Housing:** renters are Eligible 9.5% of the time vs 24.3% for owners - rent eats into disposable income.

## Median profile per eligibility class

| emi_eligibility   |   monthly_salary |   credit_score |   disposable_income |   debt_to_income |   requested_emi |   max_monthly_emi |
|:------------------|-----------------:|---------------:|--------------------:|-----------------:|----------------:|------------------:|
| Eligible          |            72800 |            726 |               28900 |                0 |         4416.67 |             13840 |
| High_Risk         |            63800 |            716 |               22700 |                0 |         7816.99 |             10285 |
| Not_Eligible      |            46900 |            694 |                6500 |                0 |        13050    |              2464 |

## Figures

![eda_01_target_distribution.png](figures/eda_01_target_distribution.png)
![eda_02_eligibility_by_scenario.png](figures/eda_02_eligibility_by_scenario.png)
![eda_03_drivers_by_class.png](figures/eda_03_drivers_by_class.png)
![eda_04_approval_rate_bands.png](figures/eda_04_approval_rate_bands.png)
![eda_05_correlation_heatmap.png](figures/eda_05_correlation_heatmap.png)
![eda_06_demographics.png](figures/eda_06_demographics.png)
![eda_07_scenario_amounts.png](figures/eda_07_scenario_amounts.png)

## Recommendations for lenders

- Base decisions on **affordability** (disposable income vs requested EMI) first, credit score second.
- For Vehicle and Personal loans, offer **longer tenures or smaller amounts** - they fail mostly on EMI size.
- Treat **High_Risk** as a pricing band (higher rate / co-applicant), not a rejection.
- Applicants with existing EMIs need debt-to-income checks before new credit.

Full summary statistics: `reports/eda_summary_statistics.csv`.