# Business Impact Assessment — EMIPredict AI

*Audience: lending decision-makers (banks, NBFCs, FinTech lenders) and project evaluators.*
*All figures come from the held-out test set of 60,720 applicants. The models never saw these applicants during training.*

## 1. Summary

EMIPredict AI gives a loan officer three things in under a second: an eligibility decision (Eligible / High Risk / Not Eligible),
the **maximum monthly EMI** the applicant can safely carry, and a **counter-offer** loan amount when the request is too large.
On unseen applicants it agrees with the reference decision **98.6%** of the time. It predicts the safe EMI to within **₹576** (RMSE),
and **97.5%** of its EMI estimates fall within ₹1,000 of the true value.

## 2. Speed and cost of underwriting

| Measure | Result |
|---|---|
| Time to score one applicant (laptop CPU, full pipeline incl. feature engineering) | **≈ 0.14 s** |
| Time to score 60,720 applicants in one batch | **≈ 3 s** (≈ 20,000 applicants / second) |
| Inputs needed | 25 fields an applicant can fill in a short form; no documents are parsed |

**Impact:** the brief targets an **80% cut in manual underwriting time**. The model can make the first-pass decision for every application.
Officers then only need to review the cases the model flags as *High Risk* (4.3% of applicants) or decides with low confidence.
If, say, 85–90% of files are decided automatically, the 80% target is reachable. That is an estimate; the real figure depends on the
lender's review policy.

## 3. Decision quality: what the errors cost

Test-set confusion matrix (rows = true outcome, columns = model decision):

| | → Eligible | → High Risk | → Not Eligible |
|---|---|---|---|
| **Eligible** (11,167) | 10,966 | 140 | 61 |
| **High Risk** (2,623) | 184 | 2,199 | 240 |
| **Not Eligible** (46,930) | **38** | 161 | 46,731 |

* **Costliest error: approving someone who cannot pay.** Only **38 of 46,930** unaffordable applicants (0.08%) were
  marked Eligible. This is the error that becomes a default, and it is very rare.
* **Lost business: rejecting a good customer.** Only **61 of 11,167** Eligible applicants (0.55%) were marked Not Eligible.
* **High Risk is the hardest class** (84% of them are correctly identified). Most of its errors go to a neighbouring class,
  never across the scale. That is why High Risk should go to a human or to risk-based pricing rather than an automatic decision.

## 4. Revenue opportunity: counter-offers instead of rejections

* **77% of applicants are Not Eligible as requested.** Yet **66%** of them still have real repayment capacity: their safe EMI is above the ₹500 floor,
  with a median of ₹4,850/month.
* For those applicants, the loan that fits their safe EMI at the requested tenure (12% p.a.) has a median of **≈ ₹95,000**,
  about **32%** of the median ₹3.25 lakh they asked for.
* **Recommendation:** replace a flat "No" with an automatic counter-offer ("You qualify for ₹95,000 over 36 months").
  The prediction page already shows this figure. Even a modest conversion rate on this segment adds loan volume without
  adding risk, because the offer sits inside the predicted safe EMI.

## 5. What drives risk (from EDA and model feature importance)

1. **Affordability beats credit score.** The most important features are the affordability ratio (requested EMI ÷ disposable income),
   the surplus left after the new EMI, and the savings rate. The median credit score differs by only ~30 points between Eligible (726)
   and Not Eligible (694) applicants.
2. **Existing loans** cut the approval rate from 25.8% to 7.3%. **Renting** cuts it from 24.3% to 9.5%. Both work by reducing disposable income.
3. **Ticket size by scenario:** E-commerce (26%) and Home Appliances (26%) are approved most often. Personal loans (11%) and
   Vehicle loans (11%) are approved least, because large amounts over short tenures overwhelm monthly capacity.

## 6. Recommendations for financial institutions

| # | Recommendation | Why |
|---|---|---|
| 1 | **Auto-decide Eligible and Not Eligible above a confidence threshold; route High Risk to an officer** | Captures the speed gain while keeping people involved where the model is least certain |
| 2 | **Price High Risk instead of rejecting it** (higher rate, co-applicant, shorter exposure) | 4.3% of applicants sit in this band; the brief defines it as "requires higher interest rates" |
| 3 | **Make an automatic counter-offer** using the predicted max EMI | Two-thirds of rejected applicants could afford a smaller loan |
| 4 | **Offer longer tenures for Vehicle and Personal loans** | These fail mostly on EMI size; the app's *What-if tenure* chart shows the shortest tenure that becomes Eligible |
| 5 | **Gate new credit on debt-to-income for applicants with existing EMIs** | Existing loans are the strongest negative demographic signal |
| 6 | **Use the app for pre-qualification in digital and mobile journeys** | 0.14 s scoring and a 25-field input suit instant checks |

## 7. Governance and compliance

* **Traceable decisions:** every model version, its parameters, its metrics and its training data size are recorded in **MLflow**.
  The production model is identified by the registry alias `champion`, which documents what made each decision.
* **Monitoring:** the Model Performance page shows the champion's metrics. Re-run `src/train_models.py` on fresh data and compare
  in MLflow before promoting a new version.
* **Fairness check before production:** gender and marital status are inputs. A lender should test approval rates across these groups
  and consider removing protected attributes if regulation requires it. Affordability features carry most of the signal, so the
  impact on accuracy is expected to be small. This is not yet verified.
* **Limitations:** the dataset is synthetic. Before real lending decisions, the model must be re-trained and validated on the
  institution's own repayment history, using actual defaults as the target.
