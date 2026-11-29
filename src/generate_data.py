import pandas as pd
import numpy as np

np.random.seed(42)
n = 1000
df = pd.DataFrame({
    "invoice_id": [f"INV-{i:04d}" for i in range(1, n + 1)],
    "supplier": np.random.choice(["Supplier A", "Supplier B", "Supplier C", "Supplier D"], n),
    "amount": np.round(np.random.uniform(100, 20000, n), 2),
    "invoice_date": pd.Timestamp("2026-11-01") + pd.to_timedelta(np.random.randint(0, 30, n), unit="D"),
    "original_id": "",
    "duplicate_type": "",
    "is_duplicate": False,
})

# 80 أصل موزعين على 4 أنواع
originals = df.sample(80, random_state=1)
groups = np.array_split(originals.index.to_numpy(), 4)
types = ["exact", "late_resend", "amount_diff", "name_variant"]

copies = []
next_id = n + 1
for idx, kind in zip(groups, types):
    c = df.loc[idx].copy()
    c["original_id"] = c["invoice_id"]
    c["invoice_id"] = [f"INV-{i:04d}" for i in range(next_id, next_id + len(c))]
    next_id += len(c)
    c["duplicate_type"] = kind
    c["is_duplicate"] = True

    if kind == "late_resend":
        c["invoice_date"] = c["invoice_date"] + pd.to_timedelta(np.random.randint(3, 21, len(c)), unit="D")
    elif kind == "amount_diff":
        c["amount"] = c["amount"] + 0.5
    elif kind == "name_variant":
        c["supplier"] = " " + c["supplier"].str.upper() + " "

    copies.append(c)

# نوع خامس: خطأ كتابة في رقم الفاتورة (0 كيولي O)، والباقي متطابق
typo_src = df.drop(originals.index).sample(20, random_state=2)
c = typo_src.copy()
c["original_id"] = c["invoice_id"]
c["invoice_id"] = [i.replace("0", "O", 1) for i in c["original_id"]]
c["duplicate_type"] = "typo_id"
c["is_duplicate"] = True
copies.append(c)

# كل الأصول اللي عندها نسخة معلّمة
df.loc[originals.index, "is_duplicate"] = True
df.loc[typo_src.index, "is_duplicate"] = True
df = pd.concat([df] + copies, ignore_index=True)

df.to_csv("invoices.csv", index=False)
print(df.shape, df["is_duplicate"].sum())
