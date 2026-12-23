# AuditGuard: Duplicate Invoice Candidate Detection (Learning Project)

AuditGuard is a learning project that flags possible duplicate invoices using rules in Python (pandas).
It flags **candidates for human review**. It does not confirm duplicates or fraud.

## At a glance
- **Question:** which supplier invoices look like duplicates and deserve a human check?
- **Method:** rules in pandas: same supplier, similar amount, dates close together. A strong tier marks identical item baskets within 14 days.
- **Headline result (synthetic data built by us):** the full pipeline flags 411-412 of 480 known duplicates, with 140-172 false alarms (precision 0.705-0.746, three runs).
- **Main caveat:** there are no labelled real supplier invoices, so accuracy on real data is unknown, and the thresholds were chosen on the same data.
- **Reproduce:** see [Reproduce the labelled tests](#reproduce-the-labelled-tests).

## Status
- ✅ Rule-based candidate detection (same supplier, amount within tolerance, date within window)
- ✅ Priority levels (high: gap of 7 days or less; medium: gap of up to 21 days)
- ✅ Two-tier labels: **strong** (identical basket within 336 hours, 14 days) and **weak** (amount and date only)
- ✅ Tested on synthetic data (5 random seeds)
- ✅ Labelled synthetic experiment (2,300 invoices, 480 known duplicates): recall, false alarms and window sweep
- ✅ Second labelled test (legitimate repeats 2–30 days) and a repeat with a new random seed
- ✅ Generator for the labelled tests is in the repo (`src/generate_labelled_data.py`)
- ✅ Run on real sales data (UCI Online Retail): cleaning, quality checks, tier labels
- ✅ Sensitivity checks on real data (amount tolerance and strong-tier window)
- ✅ Recall test with planted duplicates on real invoices (answers known by construction)
- ⚠️ Not tested on real supplier invoices (no labelled data)
- ⚠️ Thresholds (336-hour strong window, 21-day window, ±1.0 tolerance) were chosen on the same data

## Synthetic data results
1,100 invoices with 200 planted duplicates, 5 seeds, 21-day window.

| Metric | Mean | Range |
|---|---|---|
| Duplicates caught | 200 / 200 | 200 / 200 |
| False alarms | 21.2 | 14 – 28 |
| Precision | about 90% | 88% – 93% |

The 21-day window was chosen on this same data, so these numbers are optimistic.

## Labelled synthetic experiment
A test with known answers, built by us: 2,000 base invoices, with copies of 300 of them.
- 480 labelled duplicates: 240 originals, and 240 copies in four types: resent within 1–2 days, resent with a changed invoice number within 1–3 days, resent with a +0.5% amount within 1–5 days, and resent 5–15 days later.
- 60 legitimate repeats (copies 7–20 days later, same basket and amount), labelled as not duplicates.

**Full pipeline** (21-day window, ±1.0 tolerance, both tiers):

| Result | Value |
|---|---|
| Duplicates flagged | 411 of 480 (86%) |
| False alarms | 172 |
| Precision | 0.705 |

**Strong tier alone, by time window** (same test):

| Window | Duplicates found (of 480) | False alarms | Precision | F1 (computed) |
|---|---|---|---|---|
| 24 h | 62 | 0 | 1.000 | 0.23 |
| 48 h | 184 | 0 | 1.000 | 0.55 |
| 72 h | 266 | 0 | 1.000 | 0.71 |
| 168 h | 324 | 0 | 1.000 | 0.81 |
| 240 h | 358 | 37 | 0.906 | 0.82 |
| 336 h (current) | 394 | 61 | 0.866 | 0.84 |

What this shows:
- Below 168 hours there are no false alarms, but this is by design: the legitimate repeats in the test start at 168 hours. The test cannot separate those windows.
- From 168 to 240 hours: +34 duplicates and +37 false alarms. From 240 to 336 hours: +36 duplicates and +24 false alarms.
- Late duplicates (5–15 days) and legitimate repeats (7–20 days) have the same basket and amount. Only the time gap separates them, so no rule can remove this trade-off.
- The 336-hour window was chosen after seeing this test, so its numbers are optimistic. The best F1 on this test (336 h) depends on how we built the legitimate repeats.

### Second test and a new random seed
Test 2 changes only the legitimate repeats: copies 2–30 days later instead of 7–20 days. The planted duplicates are the same as in test 1 (same counts in every window). Then test 2 was regenerated with a new random seed (123), which gives new random draws from the same generator.

Full pipeline (21-day window, ±1.0 tolerance): duplicates found are 411 (test 1), 411 (test 2) and 412 (test 2, new seed) of 480. False alarms are 172, 140 and 154, so precision is 0.705, 0.746 and 0.728.

Strong tier alone, shown as found of 480 / false alarms / F1 (computed):

| Window | Test 1 (7–20 days) | Test 2 (2–30 days) | Test 2, new seed |
|---|---|---|---|
| 24 h | 62 / 0 / 0.23 | 62 / 0 / 0.23 | 78 / 0 / 0.28 |
| 48 h | 184 / 0 / 0.55 | 184 / 0 / 0.55 | 210 / 0 / 0.61 |
| 72 h | 266 / 0 / 0.71 | 266 / 8 / 0.71 | 276 / 8 / 0.72 |
| 168 h | 324 / 0 / 0.81 | 324 / 28 / 0.78 | 316 / 36 / 0.76 |
| 240 h | 358 / 37 / 0.82 | 358 / 45 / 0.81 | 356 / 42 / 0.81 |
| 336 h (current) | 394 / 61 / 0.84 | 394 / 59 / 0.84 | 400 / 60 / 0.85 |

What this shows:
- The results are similar on a new random draw, so they are not a fluke of one draw.
- It is not an independent test. The generator, the duplicate gaps and the legitimate repeats are still our own design.
- When legitimate repeats can start at 2 days, false alarms appear from 72 hours, not only after 168 hours.
- Larger windows were tested on the new seed only: 360 h gives 410 found / 60 false alarms / F1 0.86, 480 h gives 410 / 84 / 0.84, and 720 h gives 410 / 124 / 0.81. Nothing new is found after 360 h, because our latest planted duplicates are 15 days (361 h) apart. The peak at 360 h follows how we built the data, not real behaviour, so the strong window stays at 336 h (14 days).

### Reproduce the labelled tests
The generator is `src/generate_labelled_data.py`. It makes synthetic data only; do not commit the CSV it can write. In Google Colab:

```python
!wget -q https://raw.githubusercontent.com/Bilal-data/AuditGuard/main/src/generate_labelled_data.py
!wget -q https://raw.githubusercontent.com/Bilal-data/AuditGuard/main/src/duplicates.py
import duplicates
from generate_labelled_data import make_labelled_invoices

fake = make_labelled_invoices(seed=123)  # test 2, new seed
res = duplicates.find_duplicates(fake, date_window_days=21, amount_tolerance=1.0)
found = int((res["duplicate_flag"] & res["is_duplicate"]).sum())
false_alarms = int((res["duplicate_flag"] & ~res["is_duplicate"]).sum())
print(found, false_alarms)  # expected: 412 154
```

Other runs (full pipeline, found / false alarms):
- Test 1: `make_labelled_invoices(seed=7, legit_gap_hours=(168, 481))` gives 411 / 172.
- Test 2: `make_labelled_invoices(seed=7)` gives 411 / 140.

## Real data: UCI Online Retail (sales data)
- Cleaned to 18,536 invoices and 4,339 customers (cancellations, missing customer IDs and quantities ≤ 0 removed).
- Quality checks passed: 0 missing values, 0 duplicate invoice IDs, 4 zero or negative amounts (kept), dates within range.
- Pipeline flags **337 invoices**: 184 high priority, 153 medium priority.
- Of the 337, **106 are strong** (identical basket within 336 hours) and **231 are weak**. With the earlier 24-hour window, 65 were strong.

**Amount tolerance sensitivity (same data, 336-hour strong window):**

| Amount tolerance | Flagged | Strong | Weak |
|---|---|---|---|
| Absolute ±1.0 (default) | 337 | 106 | 231 |
| Relative 0.5% | 356 | 106 | 250 |
| Relative 1% | 533 | 106 | 427 |
| Relative 2% | 812 | 106 | 706 |
| Relative 5% | 1,660 | 108 | 1,552 |

The strong tier barely changes with tolerance (106 to 108). The weak tier grows quickly with a looser tolerance. The absolute ±1.0 stays as the default, because there are no labels to show that a looser tolerance is more accurate.

**Recall test with planted duplicates:** copies of real invoices with known answers, built in memory and not saved. Each cell shows flagged / strong for the planted copies, with the 336-hour strong window.

| Planted duplicate type | At ±1.0 | At 5% |
|---|---|---|
| Resent the same day (+2 hours), same amount and basket | 60 / 60 | 60 / 60 |
| Amount +0.50, +1 day, same basket | 60 / 60 | 60 / 60 |
| Resent 5–15 days later, same amount and basket | 60 / 56 | 60 / 56 |
| Amount +5%, +3 days | 3 / 1 | 60 / 60 |
| Resent 40 days later (outside 21-day window) | 1 / 0 (coincidence) | 5 / 0 (coincidence) |

The ±1.0 tolerance misses amount differences above about 20 (3 of 60 planted 5% differences were found). A 5% tolerance finds them, but flags 1,660 invoices. The default stays at ±1.0.

**Exploratory review (notebook, not part of the pipeline, earlier 24-hour run):**
- Random sample of 20 flagged invoices: 24 partner pairs. 12 pairs have identical products and quantities, and 5 of those are within 2 hours.
- Strong tier at 24 hours: 65 invoices. 20 of them belong to one customer, who has 34 invoices and only 3 distinct baskets. The other 45 belong to 20 customers. This was not re-checked at 336 hours.
- Strong-tier size by window: 47 (1 h), 62 (6 h), 65 (24 h), 74 (48 h), 86 (7 days), 106 (14 days). There is no clear break at any of these windows, so the window is a choice, not a finding.
- Cancellation signal (small sample): same customer and same basket within 1 hour, 25% were later cancelled (7 of 28), compared with 2.4% for pairs 30–60 days apart and 0.9% for random pairs.

## Limits
- UCI Online Retail is sales data, not supplier invoices. "Duplicate" here means similar orders close in time.
- There are no labels on real data, so precision on real data cannot be measured.
- The 21-day window, the 336-hour strong window and the ±1.0 tolerance were chosen on the same data (risk of overfitting). The 336-hour value replaced 24 hours after the labelled synthetic test, so it reflects our own test design.
- The labelled synthetic test was built by us. Its false-alarm numbers only show what happens when legitimate repeats fall 7–20 days apart (test 1) or 2–30 days apart (test 2). Real repeat patterns are unknown.
- Windows below 7 days show no false alarms in the synthetic test by design, so this test cannot choose among them.
- The new-seed run is a re-draw from the same generator, not independent data. It shows the results are not a fluke of one draw, not that the design matches real invoices.
- Windows above 336 hours were tested on one seed only (123). The F1 peak at 360 h matches the longest duplicate gap we planted (361 h), so the best window on real invoices is unknown.
- In our search we found no public labelled benchmark for duplicate invoices and no published precision or recall on real invoices, so these numbers cannot be compared with published results.
- The weak tier depends strongly on the tolerance (337 to 1,660 flagged across the checks).
- The planted-duplicate test measures recall only for the types we planted. It says nothing about false alarms on real data.
- The strong tier is concentrated: at 24 hours, 20 of its 65 invoices came from one customer. This was not re-checked at 336 hours.
- Repeat orders are normal in sales data. A quick cancellation may be a correction, not fraud.
- Samples are small (20 invoices; 28 pairs for the cancellation signal).
- The invoice-number similarity check is noisy (3,600+ close pairs) and is not reliable yet.

## Next steps
1. Test on real anonymized supplier invoices. Ask an accountant to label a sample of flagged invoices (duplicate or not), which gives the first real precision. Rough sample sizes for a 95% interval in the worst case: about 100 labelled flags for ±10 points of precision, about 385 for ±5 points. Estimating recall needs far more, because duplicates are rare among unflagged invoices (at a 1% rate, a sample of 385 unflagged invoices contains about 4 duplicates).
2. Choose the time window from real payment delays. The labelled synthetic test shows the window is a trade-off; real labels should decide it.
3. Check the high-volume customer pattern before drawing conclusions.
4. Test a different generator design (other gap ranges), kept unseen until the window is final.

## Important
Flagged invoices are candidates for human review, not confirmed duplicates. Human verification is required before any payment decision.
Raw and flagged data are not included in this repository.
