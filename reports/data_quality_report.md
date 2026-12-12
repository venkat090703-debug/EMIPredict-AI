# Data Quality Report

Raw rows: **404,800**, columns: **27**

## Missing values (raw)

| Column | Missing |
|---|---|
| education | 2,404 |
| monthly_rent | 2,426 |
| credit_score | 2,420 |
| bank_balance | 2,426 |
| emergency_fund | 2,351 |

## Numeric columns stored as text

| Column | Malformed | Examples |
|---|---|---|
| age | 3 | 58.0.0, 38.0.0, 32.0.0 |
| monthly_salary | 1,993 | 64300.0.0, 23400.0.0.0, 22500.0.0, 22600.0.0, 111900.0.0 |
| bank_balance | 1,966 | 270700.0.0, 232900.0.0, 479700.0.0, 157600.0.0, 561400.0.0 |

## Gender spelling variants

- `Male`: 237,427
- `Female`: 158,351
- `MALE`: 1,865
- `M`: 1,843
- `male`: 1,815
- `F`: 1,171
- `female`: 1,165
- `FEMALE`: 1,163

## Out-of-range values

- credit_score_below_300: 1,566
- credit_score_above_850: 3,210
- monthly_salary_below_15k: 6,447
- monthly_salary_above_200k: 3,618
- max_monthly_emi_above_50k: 458

## Cleaning actions

- age_unparseable_to_nan: 0
- monthly_salary_unparseable_to_nan: 0
- years_of_employment_unparseable_to_nan: 0
- monthly_rent_unparseable_to_nan: 0
- family_size_unparseable_to_nan: 0
- dependents_unparseable_to_nan: 0
- school_fees_unparseable_to_nan: 0
- college_fees_unparseable_to_nan: 0
- travel_expenses_unparseable_to_nan: 0
- groceries_utilities_unparseable_to_nan: 0
- other_monthly_expenses_unparseable_to_nan: 0
- current_emi_amount_unparseable_to_nan: 0
- credit_score_unparseable_to_nan: 0
- bank_balance_unparseable_to_nan: 14
- emergency_fund_unparseable_to_nan: 0
- requested_amount_unparseable_to_nan: 0
- requested_tenure_unparseable_to_nan: 0
- max_monthly_emi_unparseable_to_nan: 0
- gender_invalid_set_nan: 0
- marital_status_invalid_set_nan: 0
- education_invalid_set_nan: 0
- employment_type_invalid_set_nan: 0
- company_type_invalid_set_nan: 0
- house_type_invalid_set_nan: 0
- existing_loans_invalid_set_nan: 0
- emi_scenario_invalid_set_nan: 0
- monthly_rent_filled_zero_non_renters: 1487
- credit_score_clipped: 4776
- negative_money_values_clipped: 0
- rows_dropped_missing_target: 0
- duplicate_rows_dropped: 0
- remaining_missing: {'education': 2404, 'monthly_rent': 939, 'credit_score': 2420, 'bank_balance': 2440, 'emergency_fund': 2351}
- final_rows: 404800

## Validation checks

All passed

## Split sizes

- clean_rows: 404,800
- train: 283,360
- validation: 60,720
- test: 60,720
- app_sample: 20,000