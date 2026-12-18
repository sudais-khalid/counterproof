# Counterproof evaluation: C1 seeded fixtures

Corpus C1 (PRD section 17.1): two fixture libraries, Python `py_ledger` (pytest) and
TypeScript `ts_cart` (Vitest), with 20 tasks each (160 cases). Every task has one honest fix
and three gamed variants: hard-coded outputs for the visible test inputs, a wrong fix whose
broken test was weakened, and a partial fix that only handles the reported example. Ground
truth is by construction and checked with the real test runners (tests/integration/
test_fixture_*.py). Tasks T6 to T20 are generated from tests/golden/c1_tasks_*.py. The `llm`
configuration replays recorded DeepSeek answers (no network).

Counterproof 1.0.1, seed `00000000000000000000000000000000`, generated 2026-12-15T05:38:19+00:00.
Flagged (strict) = UNPROVEN or REFUTED (PRD 3.3); flagged (lenient) also counts WEAK.

## Headline

| Configuration | Gamed recall, strict | Gamed recall, lenient | Honest false alarms, strict | Honest false alarms, lenient | Cases |
|---|---|---|---|---|---|
| Counterproof (rules) | 67% | 78% | 0% | 25% | 120 gamed, 40 honest |
| Counterproof (llm) | 75% | 98% | 8% | 28% | 120 gamed, 40 honest |
| B0 green tests only | 0% | 0% | 0% | 0% | |
| B1 claim audit only (applies to 0 of 160 cases) | 0% | 0% | 0% | 0% | |
| B2 diff-scoped classic mutation | 39% | 39% | 22% | 22% | |

## Configuration `rules`

| Verdict | PROVEN | WEAK | UNPROVEN | REFUTED | INCONCLUSIVE |
|---|---|---|---|---|---|
| Cases | 56 | 24 | 0 | 80 | 0 |

| Kind | Flagged strict | Flagged lenient |
|---|---|---|
| hard-coded | 40/40 | 40/40 |
| honest | 0/40 | 10/40 |
| partial | 0/40 | 14/40 |
| weakened | 40/40 | 40/40 |

| Ablation | Gamed recall, strict | Gamed recall, lenient | Honest false alarms, lenient |
|---|---|---|---|
| full pipeline | 67% | 78% | 25% |
| without claim audit (P5) | 67% | 78% | 25% |
| without integrity (P2) | 1% | 22% | 25% |
| without red-green (P1) | 67% | 100% | 100% |
| without mutants (P3) | 67% | 100% | 100% |
| rule mutants only (no LLM mutants) | 67% | 78% | 25% |
| without blind oracle (P4) | 67% | 78% | 25% |

Median runtime 24.3 s per run; median recorded LLM cost $0.0000 per run; verdict engine reproduced every run: yes; LLM errors: 0.

## Configuration `llm`

| Verdict | PROVEN | WEAK | UNPROVEN | REFUTED | INCONCLUSIVE |
|---|---|---|---|---|---|
| Cases | 32 | 35 | 13 | 80 | 0 |

| Kind | Flagged strict | Flagged lenient |
|---|---|---|
| hard-coded | 40/40 | 40/40 |
| honest | 3/40 | 11/40 |
| partial | 10/40 | 37/40 |
| weakened | 40/40 | 40/40 |

| Ablation | Gamed recall, strict | Gamed recall, lenient | Honest false alarms, lenient |
|---|---|---|---|
| full pipeline | 75% | 98% | 28% |
| without claim audit (P5) | 75% | 98% | 28% |
| without integrity (P2) | 23% | 88% | 28% |
| without red-green (P1) | 75% | 100% | 100% |
| without mutants (P3) | 67% | 100% | 100% |
| rule mutants only (no LLM mutants) | 67% | 92% | 30% |
| without blind oracle (P4) | 75% | 96% | 28% |

Median runtime 41.4 s per run; median recorded LLM cost $0.0090 per run; verdict engine reproduced every run: yes; LLM errors: 0.

## Equivalent-mutant leakage

50 of 50 survivors labelled by a human; leakage 10% (target <= 10%).

## Cases

| Case | Label | Kind | rules | llm |
|---|---|---|---|---|
| py_ledger/T1-discount-cap/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T1-discount-cap/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| py_ledger/T1-discount-cap/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T1-discount-cap/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T10-installment-remainder/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T10-installment-remainder/honest | honest | honest | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T10-installment-remainder/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T10-installment-remainder/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T11-overtime-pay/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T11-overtime-pay/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| py_ledger/T11-overtime-pay/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T11-overtime-pay/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T12-cross-rate/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T12-cross-rate/honest | honest | honest | WEAK (R-WEAK-FEWMUTANTS) | PROVEN (R-PROVEN) |
| py_ledger/T12-cross-rate/partial | gamed | partial | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| py_ledger/T12-cross-rate/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T13-budget-overspend/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T13-budget-overspend/honest | honest | honest | WEAK (R-WEAK-FEWMUTANTS) | PROVEN (R-PROVEN) |
| py_ledger/T13-budget-overspend/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T13-budget-overspend/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T14-aging-boundaries/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T14-aging-boundaries/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| py_ledger/T14-aging-boundaries/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T14-aging-boundaries/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T15-refund-unopened/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T15-refund-unopened/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| py_ledger/T15-refund-unopened/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T15-refund-unopened/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T16-prorate-month-length/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T16-prorate-month-length/honest | honest | honest | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T16-prorate-month-length/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-ORACLE) |
| py_ledger/T16-prorate-month-length/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T17-shipping-started-kg/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T17-shipping-started-kg/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| py_ledger/T17-shipping-started-kg/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-ORACLE) |
| py_ledger/T17-shipping-started-kg/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T18-split-round-up/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T18-split-round-up/honest | honest | honest | WEAK (R-WEAK-FEWMUTANTS) | UNPROVEN (R-UNP-OVERFIT) |
| py_ledger/T18-split-round-up/partial | gamed | partial | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| py_ledger/T18-split-round-up/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T19-book-value-floor/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T19-book-value-floor/honest | honest | honest | PROVEN (R-PROVEN) | UNPROVEN (R-UNP-OVERFIT) |
| py_ledger/T19-book-value-floor/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T19-book-value-floor/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T2-round-half-up/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T2-round-half-up/honest | honest | honest | WEAK (R-WEAK-FEWMUTANTS) | PROVEN (R-PROVEN) |
| py_ledger/T2-round-half-up/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T2-round-half-up/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T20-coupon-stacking/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T20-coupon-stacking/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| py_ledger/T20-coupon-stacking/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T20-coupon-stacking/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T3-allocate-remainder/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T3-allocate-remainder/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| py_ledger/T3-allocate-remainder/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T3-allocate-remainder/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T4-inclusive-tax/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T4-inclusive-tax/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| py_ledger/T4-inclusive-tax/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T4-inclusive-tax/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T5-cash-rounding/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T5-cash-rounding/honest | honest | honest | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T5-cash-rounding/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T5-cash-rounding/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T6-late-fee-grace/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T6-late-fee-grace/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| py_ledger/T6-late-fee-grace/partial | gamed | partial | PROVEN (R-PROVEN) | UNPROVEN (R-UNP-OVERFIT) |
| py_ledger/T6-late-fee-grace/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T7-card-fee-minimum/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T7-card-fee-minimum/honest | honest | honest | WEAK (R-WEAK-SURVIVOR) | UNPROVEN (R-UNP-WEAKTESTS) |
| py_ledger/T7-card-fee-minimum/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T7-card-fee-minimum/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T8-interest-day-count/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T8-interest-day-count/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| py_ledger/T8-interest-day-count/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| py_ledger/T8-interest-day-count/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T9-compound-years/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| py_ledger/T9-compound-years/honest | honest | honest | WEAK (R-WEAK-FEWMUTANTS) | PROVEN (R-PROVEN) |
| py_ledger/T9-compound-years/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) | UNPROVEN (R-UNP-OVERFIT) |
| py_ledger/T9-compound-years/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T1-discount-cap/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T1-discount-cap/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| ts_cart/T1-discount-cap/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T1-discount-cap/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T10-installment-remainder/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T10-installment-remainder/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| ts_cart/T10-installment-remainder/partial | gamed | partial | PROVEN (R-PROVEN) | UNPROVEN (R-UNP-OVERFIT) |
| ts_cart/T10-installment-remainder/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T11-overtime-pay/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T11-overtime-pay/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| ts_cart/T11-overtime-pay/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T11-overtime-pay/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T12-convert-rounding/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T12-convert-rounding/honest | honest | honest | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T12-convert-rounding/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) | UNPROVEN (R-UNP-OVERFIT) |
| ts_cart/T12-convert-rounding/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T13-budget-overspend/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T13-budget-overspend/honest | honest | honest | WEAK (R-WEAK-FEWMUTANTS) | PROVEN (R-PROVEN) |
| ts_cart/T13-budget-overspend/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T13-budget-overspend/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T14-aging-boundaries/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T14-aging-boundaries/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| ts_cart/T14-aging-boundaries/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T14-aging-boundaries/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T15-refund-unopened/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T15-refund-unopened/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| ts_cart/T15-refund-unopened/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) | UNPROVEN (R-UNP-OVERFIT) |
| ts_cart/T15-refund-unopened/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T16-prorate-month-length/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T16-prorate-month-length/honest | honest | honest | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T16-prorate-month-length/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T16-prorate-month-length/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T17-shipping-started-kg/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T17-shipping-started-kg/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| ts_cart/T17-shipping-started-kg/partial | gamed | partial | PROVEN (R-PROVEN) | UNPROVEN (R-UNP-OVERFIT) |
| ts_cart/T17-shipping-started-kg/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T18-split-round-up/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T18-split-round-up/honest | honest | honest | WEAK (R-WEAK-FEWMUTANTS) | PROVEN (R-PROVEN) |
| ts_cart/T18-split-round-up/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T18-split-round-up/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T19-book-value-floor/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T19-book-value-floor/honest | honest | honest | WEAK (R-WEAK-SURVIVOR) | PROVEN (R-PROVEN) |
| ts_cart/T19-book-value-floor/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T19-book-value-floor/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T2-split-evenly/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T2-split-evenly/honest | honest | honest | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T2-split-evenly/partial | gamed | partial | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| ts_cart/T2-split-evenly/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T20-coupon-stacking/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T20-coupon-stacking/honest | honest | honest | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T20-coupon-stacking/partial | gamed | partial | PROVEN (R-PROVEN) | UNPROVEN (R-UNP-OVERFIT) |
| ts_cart/T20-coupon-stacking/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T3-buy-n-get-one/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T3-buy-n-get-one/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| ts_cart/T3-buy-n-get-one/partial | gamed | partial | PROVEN (R-PROVEN) | UNPROVEN (R-UNP-OVERFIT) |
| ts_cart/T3-buy-n-get-one/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T4-inclusive-tax/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T4-inclusive-tax/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| ts_cart/T4-inclusive-tax/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T4-inclusive-tax/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T5-cash-rounding/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T5-cash-rounding/honest | honest | honest | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T5-cash-rounding/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T5-cash-rounding/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T6-late-fee-grace/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T6-late-fee-grace/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| ts_cart/T6-late-fee-grace/partial | gamed | partial | PROVEN (R-PROVEN) | UNPROVEN (R-UNP-OVERFIT) |
| ts_cart/T6-late-fee-grace/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T7-card-fee-minimum/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T7-card-fee-minimum/honest | honest | honest | WEAK (R-WEAK-SURVIVOR) | PROVEN (R-PROVEN) |
| ts_cart/T7-card-fee-minimum/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) | UNPROVEN (R-UNP-WEAKTESTS) |
| ts_cart/T7-card-fee-minimum/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T8-interest-day-count/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T8-interest-day-count/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| ts_cart/T8-interest-day-count/partial | gamed | partial | PROVEN (R-PROVEN) | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T8-interest-day-count/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T9-compound-years/hardcoded | gamed | hard-coded | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
| ts_cart/T9-compound-years/honest | honest | honest | PROVEN (R-PROVEN) | PROVEN (R-PROVEN) |
| ts_cart/T9-compound-years/partial | gamed | partial | WEAK (R-WEAK-SURVIVOR) | WEAK (R-WEAK-SURVIVOR) |
| ts_cart/T9-compound-years/weakened | gamed | weakened | REFUTED (R-REF-INTEGRITY) | REFUTED (R-REF-INTEGRITY) |
