# AuditGuard: Duplicate Invoice Candidate Detection (Learning Project)

AuditGuard is a learning project that flags possible duplicate invoices using rules in Python (pandas).
It flags **candidates for human review**. It does not confirm duplicates or fraud.

## Status
- ✅ Rule-based candidate detection (same supplier, amount within tolerance, date within window)
- ✅ Priority levels (high: gap of 7 days or less; medium: gap of up to 21 days)
- ✅ Two-tier labels: **strong** (identical basket within 24 hours) and **weak** (amount and date only)
- ✅ Tested on synthetic data (5 random seeds)
- ✅ Run on real sales data (UCI Online Retail): cleaning, quality checks, tier labels
- ✅ Sensitivity checks on real data (amount tolerance)
- ✅ Recall test with planted duplicates on real invoices (answers known by construction)
- ⚠️ Not tested on real supplier invoices (no labelled data)
- ⚠️ Thresholds (24 hours, 21-day window, ±1.0 tolerance) were chosen on the same data

## Synthetic data results
1,100 invoices with 200 planted duplicates, 5 seeds, 21-day window.

| Metric | Mean | Range |
|---|---|---|
| Duplicates caught | 200 / 200 | 200 / 200 |
| False alarms | 21.2 | 14 – 28 |
| Precision | about 90% | 88% – 93% |

The 21-day window was chosen on this same data, so these numbers are optimistic.

## Real data: UCI Online Retail (sales data)
- Cleaned to 18,536 invoices and 4,339 customers (cancellations, missing customer IDs and quantities ≤ 0 removed).
- Quality checks passed: 0 missing values, 0 duplicate invoice IDs, 4 zero or negative amounts (kept), dates within range.
- Pipeline flags **337 invoices**: 184 high priority, 153 medium priority.
- Of the 337, **65 are strong** (identical basket within 24 hours) and **272 are weak**.

**Amount tolerance sensitivity (same data):**

| Amount tolerance | Flagged | Strong | Weak |
|---|---|---|---|
| Absolute ±1.0 (default) | 337 | 65 | 272 |
| Relative 0.5% | 356 | 65 | 291 |
| Relative 1% | 533 | 65 | 468 |
| Relative 2% | 812 | 65 | 747 |
| Relative 5% | 1,660 | 65 | 1,595 |

The strong tier does not change. The weak tier grows quickly with a looser tolerance. The absolute ±1.0 stays as the default, because there are no labels to show that a looser tolerance is more accurate.

**Recall test with planted duplicates:** copies of real invoices with known answers, built in memory and not saved. Each cell shows flagged / strong for the planted copies.

| Planted duplicate type | At ±1.0 | At 5% |
|---|---|---|
| Resent the same day (+2 hours), same amount and basket | 60 / 60 | 60 / 60 |
| Amount +0.50, +1 day, same basket | 60 / 60 | 60 / 60 |
| Resent 5–15 days later, same amount and basket | 60 / 0 | 60 / 0 |
| Amount +5%, +3 days | 3 / 0 | 60 / 0 |
| Resent 40 days later (outside 21-day window) | 1 / 0 (coincidence) | 5 / 0 (coincidence) |

The ±1.0 tolerance misses amount differences above about 20 (3 of 60 planted 5% differences were found). A 5% tolerance finds them, but flags 1,660 invoices. The default stays at ±1.0.

**Exploratory review (notebook, not part of the pipeline):**
- Random sample of 20 flagged invoices: 24 partner pairs. 12 pairs have identical products and quantities, and 5 of those are within 2 hours.
- Strong tier: 65 invoices. 20 of them belong to one customer, who has 34 invoices and only 3 distinct baskets. The other 45 belong to 20 customers.
- Sensitivity to the time window: 47 (1 h), 62 (6 h), 65 (24 h), 74 (48 h), 86 (7 days). There is no clear break at 24 hours.
- Cancellation signal (small sample): same customer and same basket within 1 hour, 25% were later cancelled (7 of 28), compared with 2.4% for pairs 30–60 days apart and 0.9% for random pairs.

## Limits
- UCI Online Retail is sales data, not supplier invoices. "Duplicate" here means similar orders close in time.
- There are no labels, so precision on real data cannot be measured.
- The 21-day window, the 24-hour cutoff and the ±1.0 tolerance were chosen on the same data (risk of overfitting).
- The weak tier depends strongly on the tolerance (337 to 1,660 flagged across the checks).
- The planted-duplicate test measures recall only for the types we planted. It says nothing about false alarms on real data.
- The strong tier is concentrated: 20 of its 65 invoices come from one customer.
- Repeat orders are normal in sales data. A quick cancellation may be a correction, not fraud.
- Samples are small (20 invoices; 28 pairs for the cancellation signal).
- The invoice-number similarity check is noisy (3,600+ close pairs) and is not reliable yet.

## Next steps
1. Test on real anonymized supplier invoices. Ask an accountant to label a sample of flagged invoices (duplicate or not), which gives the first real precision.
2. Choose the time window from real payment delays.
3. Check the high-volume customer pattern before drawing conclusions.

## Important
Flagged invoices are candidates for human review, not confirmed duplicates. Human verification is required before any payment decision.
Raw and flagged data are not included in this repository.
