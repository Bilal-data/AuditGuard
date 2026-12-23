"""Synthetic labelled invoices for testing AuditGuard (no real data).

Built by us, so every result depends on our design choices: the gaps, the mix
of duplicate types and the legitimate repeats. Use it to compare settings, not
to claim accuracy on real invoices.

Layout (default settings, 2,300 rows):
  - 2,000 base invoices (50 suppliers, 30 product codes, 1-4 items each)
  - 300 base invoices are copied; 240 of them are labelled as originals
  - 240 labelled copies in four types:
      dup_next_day        1-48 h later, same amount
      dup_number_changed  24-72 h later, same amount (new invoice number)
      dup_small_diff      24-120 h later, amount x 1.005
      dup_late            120-360 h later (5-15 days), same amount
  - 60 legitimate repeats (same basket and amount, labelled NOT duplicates)
    at 48-720 h later by default (2-30 days)

Columns: invoice_id, supplier, invoice_date, basket, amount, is_duplicate,
duplicate_type. The generated CSV is test data; do not commit it.

Usage:
    python generate_labelled_data.py          # seed 123
    python generate_labelled_data.py 7        # another seed
"""
import sys

import numpy as np
import pandas as pd

N_CODES = 30
N_BASE = 2000


def make_labelled_invoices(seed=123, legit_gap_hours=(48, 721)):
    """Return the labelled synthetic invoice table.

    seed: random seed (the same seed gives the same table).
    legit_gap_hours: (low, high) hours between a legitimate repeat and its
        source invoice; high is exclusive. (48, 721) = 2-30 days.
    """
    rng = np.random.default_rng(seed)
    codes = [f"ITEM{k:03d}" for k in range(N_CODES)]
    price = {c: round(float(rng.uniform(2, 60)), 2) for c in codes}

    def make_basket(n_items):
        chosen = rng.choice(codes, size=n_items, replace=False)
        qty = rng.integers(1, 6, size=n_items)
        text = "|".join(sorted(f"{c}:{q}" for c, q in zip(chosen, qty)))
        total = round(sum(price[c] * q for c, q in zip(chosen, qty)), 2)
        return text, total

    n = N_BASE
    items = [make_basket(int(rng.integers(1, 5))) for _ in range(n)]
    base = pd.DataFrame({
        "invoice_id": [f"B{i:05d}" for i in range(n)],
        "supplier": [f"S{s:03d}" for s in rng.integers(1, 51, size=n)],
        "invoice_date": pd.Timestamp("2026-01-01")
        + pd.to_timedelta(rng.integers(0, 180 * 24 * 60, size=n), unit="min"),
        "basket": [b for b, _ in items],
        "amount": [t for _, t in items],
        "is_duplicate": False,
        "duplicate_type": "",
    })

    # 300 source invoices; the first 240 are labelled as duplicate originals.
    idx = rng.choice(n, size=300, replace=False)
    base.loc[idx[:240], "is_duplicate"] = True
    base.loc[idx[:240], "duplicate_type"] = "original"
    src = base.iloc[idx].reset_index(drop=True)

    def copy_block(sub, kind, lo_h, hi_h, factor, is_dup):
        out = sub.copy()
        out["invoice_id"] = kind + "_" + sub["invoice_id"]
        out["invoice_date"] = sub["invoice_date"] + pd.to_timedelta(
            rng.integers(lo_h, hi_h, size=len(sub)), unit="h"
        )
        out["amount"] = (sub["amount"] * factor).round(2)
        out["is_duplicate"] = is_dup
        out["duplicate_type"] = kind
        return out

    legit_lo, legit_hi = legit_gap_hours
    copies = pd.concat([
        copy_block(src.iloc[0:60], "dup_next_day", 1, 49, 1.0, True),
        copy_block(src.iloc[60:120], "dup_number_changed", 24, 73, 1.0, True),
        copy_block(src.iloc[120:180], "dup_small_diff", 24, 121, 1.005, True),
        copy_block(src.iloc[180:240], "dup_late", 120, 361, 1.0, True),
        copy_block(src.iloc[240:300], "legit_repeat", legit_lo, legit_hi, 1.0, False),
    ], ignore_index=True)

    return pd.concat([base, copies], ignore_index=True)


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 123
    fake = make_labelled_invoices(seed=seed)
    fake.to_csv("fake_invoices.csv", index=False)
    print(fake.shape)
    print(fake["duplicate_type"].value_counts())
    print("Labelled duplicates:", int(fake["is_duplicate"].sum()))
  
