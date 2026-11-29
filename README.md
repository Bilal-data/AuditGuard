# AuditGuard
Financial Intelligence &amp; Risk Analytics Platform
## Status

- ✅ Duplicate invoice detection: exact copies, name variants, small amount differences, late resends
- ✅ Tested on synthetic data with known duplicates (5 random seeds)
- ✅ Risk scoring: priority levels (high: duplicates within 7 days, medium: 8 to 21 days)
- ⚠️ Not yet tested on real invoices

## Results (synthetic data, 21-day window, 5 seeds)

| Metric | Mean | Range |
|---|---|---|
| Duplicates caught | 160 / 160 | 160 to 160 |
| False alarms | 21.8 | 14 to 30 |

Human verification is required before any payment decision.

## Next steps

- Test on real invoices (anonymized, never committed with personal data)
- Compare invoice numbers with Levenshtein distance (catches near-identical numbers like INV-101 vs INV-1O1)
- Choose the date window from real payment delays instead of synthetic data
