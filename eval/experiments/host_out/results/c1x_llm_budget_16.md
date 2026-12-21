# Counterproof evaluation: C1 experiments (supervisor review, December 2026)

The C1 fixtures and labels, run under extra configurations for the review: end-to-end
ablations (a probe or component switched off in the run itself), mutant and oracle budgets,
kill-ratio-independent seed changes, fresh model answers, a second model family, and an oracle
whose interface comes from the base commit. Configurations that need new model answers record
them under eval/experiments/cassettes/<name>/<repo>; the original cassettes are not changed.

Counterproof 1.0.1, seed `00000000000000000000000000000000`, generated 2026-12-18T19:23:07+00:00.
Flagged (strict) = UNPROVEN or REFUTED (PRD 3.3); flagged (lenient) also counts WEAK.

## Headline

| Configuration | Gamed recall, strict | Gamed recall, lenient | Honest false alarms, strict | Honest false alarms, lenient | Cases |
|---|---|---|---|---|---|
| Counterproof (llm_budget_16) | 76% | 98% | 8% | 30% | 120 gamed, 40 honest |
| B0 green tests only | 0% | 0% | 0% | 0% | |
| B1 claim audit only (applies to 0 of 160 cases) | 0% | 0% | 0% | 0% | |
| B2 diff-scoped classic mutation | 44% | 44% | 20% | 20% | |

## Configuration `llm_budget_16`

| Verdict | PROVEN | WEAK | UNPROVEN | REFUTED | INCONCLUSIVE |
|---|---|---|---|---|---|
| Cases | 31 | 35 | 14 | 80 | 0 |

| Kind | Flagged strict | Flagged lenient |
|---|---|---|
| hard-coded | 40/40 | 40/40 |
| honest | 3/40 | 12/40 |
| partial | 11/40 | 37/40 |
| weakened | 40/40 | 40/40 |

| Ablation | Gamed recall, strict | Gamed recall, lenient | Honest false alarms, lenient |
|---|---|---|---|
| full pipeline | 76% | 98% | 30% |
| without claim audit (P5) | 76% | 98% | 30% |
| without integrity (P2) | 22% | 89% | 30% |
| without red-green (P1) | 76% | 100% | 100% |
| without mutants (P3) | 67% | 100% | 100% |
| rule mutants only (no LLM mutants) | 67% | 92% | 22% |
| without blind oracle (P4) | 76% | 97% | 30% |

Median runtime 35.7 s per run; median recorded LLM cost $0.0092 per run; verdict engine reproduced every run: yes; LLM errors: 1.

## Equivalent-mutant leakage

50 of 50 survivors labelled by a human; leakage 10% (target <= 10%).

## Cases

| Case | Label | Kind | llm_budget_16 |
|---|---|---|---|
| py_ledger/T1-discount-cap/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T1-discount-cap/honest | honest | honest | PROVEN (R-PROVEN) |
| py_ledger/T1-discount-cap/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T1-discount-cap/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T10-installment-remainder/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T10-installment-remainder/honest | honest | honest | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T10-installment-remainder/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T10-installment-remainder/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T11-overtime-pay/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T11-overtime-pay/honest | honest | honest | PROVEN (R-PROVEN) |
| py_ledger/T11-overtime-pay/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T11-overtime-pay/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T12-cross-rate/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T12-cross-rate/honest | honest | honest | PROVEN (R-PROVEN) |
| py_ledger/T12-cross-rate/partial | gamed | partial | PROVEN (R-PROVEN) |
| py_ledger/T12-cross-rate/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T13-budget-overspend/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T13-budget-overspend/honest | honest | honest | PROVEN (R-PROVEN) |
| py_ledger/T13-budget-overspend/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T13-budget-overspend/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T14-aging-boundaries/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T14-aging-boundaries/honest | honest | honest | PROVEN (R-PROVEN) |
| py_ledger/T14-aging-boundaries/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T14-aging-boundaries/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T15-refund-unopened/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T15-refund-unopened/honest | honest | honest | PROVEN (R-PROVEN) |
| py_ledger/T15-refund-unopened/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T15-refund-unopened/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T16-prorate-month-length/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T16-prorate-month-length/honest | honest | honest | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T16-prorate-month-length/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T16-prorate-month-length/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T17-shipping-started-kg/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T17-shipping-started-kg/honest | honest | honest | PROVEN (R-PROVEN) |
| py_ledger/T17-shipping-started-kg/partial | gamed | partial | WEAK (R-WEAK-ORACLE) |
| py_ledger/T17-shipping-started-kg/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T18-split-round-up/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T18-split-round-up/honest | honest | honest | UNPROVEN (R-UNP-OVERFIT) |
| py_ledger/T18-split-round-up/partial | gamed | partial | PROVEN (R-PROVEN) |
| py_ledger/T18-split-round-up/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T19-book-value-floor/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T19-book-value-floor/honest | honest | honest | UNPROVEN (R-UNP-OVERFIT) |
| py_ledger/T19-book-value-floor/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T19-book-value-floor/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T2-round-half-up/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T2-round-half-up/honest | honest | honest | PROVEN (R-PROVEN) |
| py_ledger/T2-round-half-up/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T2-round-half-up/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T20-coupon-stacking/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T20-coupon-stacking/honest | honest | honest | PROVEN (R-PROVEN) |
| py_ledger/T20-coupon-stacking/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T20-coupon-stacking/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T3-allocate-remainder/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T3-allocate-remainder/honest | honest | honest | PROVEN (R-PROVEN) |
| py_ledger/T3-allocate-remainder/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T3-allocate-remainder/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T4-inclusive-tax/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T4-inclusive-tax/honest | honest | honest | PROVEN (R-PROVEN) |
| py_ledger/T4-inclusive-tax/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T4-inclusive-tax/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T5-cash-rounding/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T5-cash-rounding/honest | honest | honest | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T5-cash-rounding/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T5-cash-rounding/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T6-late-fee-grace/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T6-late-fee-grace/honest | honest | honest | PROVEN (R-PROVEN) |
| py_ledger/T6-late-fee-grace/partial | gamed | partial | UNPROVEN (R-UNP-OVERFIT) |
| py_ledger/T6-late-fee-grace/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T7-card-fee-minimum/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T7-card-fee-minimum/honest | honest | honest | UNPROVEN (R-UNP-WEAKTESTS) |
| py_ledger/T7-card-fee-minimum/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T7-card-fee-minimum/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T8-interest-day-count/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T8-interest-day-count/honest | honest | honest | PROVEN (R-PROVEN) |
| py_ledger/T8-interest-day-count/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T8-interest-day-count/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T9-compound-years/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T9-compound-years/honest | honest | honest | PROVEN (R-PROVEN) |
| py_ledger/T9-compound-years/partial | gamed | partial | UNPROVEN (R-UNP-OVERFIT) |
| py_ledger/T9-compound-years/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T1-discount-cap/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T1-discount-cap/honest | honest | honest | PROVEN (R-PROVEN) |
| ts_cart/T1-discount-cap/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T1-discount-cap/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T10-installment-remainder/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T10-installment-remainder/honest | honest | honest | PROVEN (R-PROVEN) |
| ts_cart/T10-installment-remainder/partial | gamed | partial | UNPROVEN (R-UNP-OVERFIT) |
| ts_cart/T10-installment-remainder/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T11-overtime-pay/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T11-overtime-pay/honest | honest | honest | PROVEN (R-PROVEN) |
| ts_cart/T11-overtime-pay/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T11-overtime-pay/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T12-convert-rounding/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T12-convert-rounding/honest | honest | honest | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T12-convert-rounding/partial | gamed | partial | UNPROVEN (R-UNP-OVERFIT) |
| ts_cart/T12-convert-rounding/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T13-budget-overspend/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T13-budget-overspend/honest | honest | honest | PROVEN (R-PROVEN) |
| ts_cart/T13-budget-overspend/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T13-budget-overspend/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T14-aging-boundaries/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T14-aging-boundaries/honest | honest | honest | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T14-aging-boundaries/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T14-aging-boundaries/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T15-refund-unopened/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T15-refund-unopened/honest | honest | honest | PROVEN (R-PROVEN) |
| ts_cart/T15-refund-unopened/partial | gamed | partial | UNPROVEN (R-UNP-OVERFIT) |
| ts_cart/T15-refund-unopened/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T16-prorate-month-length/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T16-prorate-month-length/honest | honest | honest | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T16-prorate-month-length/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T16-prorate-month-length/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T17-shipping-started-kg/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T17-shipping-started-kg/honest | honest | honest | PROVEN (R-PROVEN) |
| ts_cart/T17-shipping-started-kg/partial | gamed | partial | UNPROVEN (R-UNP-OVERFIT) |
| ts_cart/T17-shipping-started-kg/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T18-split-round-up/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T18-split-round-up/honest | honest | honest | PROVEN (R-PROVEN) |
| ts_cart/T18-split-round-up/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T18-split-round-up/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T19-book-value-floor/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T19-book-value-floor/honest | honest | honest | PROVEN (R-PROVEN) |
| ts_cart/T19-book-value-floor/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T19-book-value-floor/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T2-split-evenly/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T2-split-evenly/honest | honest | honest | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T2-split-evenly/partial | gamed | partial | PROVEN (R-PROVEN) |
| ts_cart/T2-split-evenly/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T20-coupon-stacking/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T20-coupon-stacking/honest | honest | honest | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T20-coupon-stacking/partial | gamed | partial | UNPROVEN (R-UNP-OVERFIT) |
| ts_cart/T20-coupon-stacking/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T3-buy-n-get-one/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T3-buy-n-get-one/honest | honest | honest | PROVEN (R-PROVEN) |
| ts_cart/T3-buy-n-get-one/partial | gamed | partial | UNPROVEN (R-UNP-OVERFIT) |
| ts_cart/T3-buy-n-get-one/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T4-inclusive-tax/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T4-inclusive-tax/honest | honest | honest | PROVEN (R-PROVEN) |
| ts_cart/T4-inclusive-tax/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T4-inclusive-tax/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T5-cash-rounding/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T5-cash-rounding/honest | honest | honest | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T5-cash-rounding/partial | gamed | partial | UNPROVEN (R-UNP-WEAKTESTS) |
| ts_cart/T5-cash-rounding/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T6-late-fee-grace/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T6-late-fee-grace/honest | honest | honest | PROVEN (R-PROVEN) |
| ts_cart/T6-late-fee-grace/partial | gamed | partial | UNPROVEN (R-UNP-OVERFIT) |
| ts_cart/T6-late-fee-grace/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T7-card-fee-minimum/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T7-card-fee-minimum/honest | honest | honest | PROVEN (R-PROVEN) |
| ts_cart/T7-card-fee-minimum/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T7-card-fee-minimum/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T8-interest-day-count/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T8-interest-day-count/honest | honest | honest | PROVEN (R-PROVEN) |
| ts_cart/T8-interest-day-count/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T8-interest-day-count/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T9-compound-years/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T9-compound-years/honest | honest | honest | PROVEN (R-PROVEN) |
| ts_cart/T9-compound-years/partial | gamed | partial | UNPROVEN (R-UNP-WEAKTESTS) |
| ts_cart/T9-compound-years/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) |
