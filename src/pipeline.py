import pandas as pd
from duplicates import find_duplicates


def load_and_clean(path):
    raw = pd.read_excel(path)
    raw["InvoiceNo"] = raw["InvoiceNo"].astype(str)
    df = raw[~raw["InvoiceNo"].str.startswith("C")]
    df = df.dropna(subset=["CustomerID"])
    df = df[df["Quantity"] > 0].copy()
    df["line_total"] = df["Quantity"] * df["UnitPrice"]
    df["item"] = df["StockCode"].astype(str) + ":" + df["Quantity"].astype(str)

    invoices = (
        df.groupby(["InvoiceNo", "CustomerID"], as_index=False)
          .agg(
              amount=("line_total", "sum"),
              invoice_date=("InvoiceDate", "min"),
              basket=("item", lambda s: "|".join(sorted(s))),
          )
          .rename(columns={"InvoiceNo": "invoice_id", "CustomerID": "supplier"})
    )
    invoices["supplier"] = invoices["supplier"].astype(int).astype(str)
    invoices["amount"] = invoices["amount"].round(2)
    invoices["invoice_date"] = pd.to_datetime(invoices["invoice_date"])
    return invoices


def quality_check(invoices):
    report = {
        "rows": len(invoices),
        "missing_values": int(invoices.isna().sum().sum()),
        "duplicate_invoice_ids": int(invoices["invoice_id"].duplicated().sum()),
        "zero_or_negative_amounts": int((invoices["amount"] <= 0).sum()),
        "dates_out_of_range": int(
            ((invoices["invoice_date"] < "2010-12-01") | (invoices["invoice_date"] > "2011-12-31")).sum()
        ),
        "customers": int(invoices["supplier"].nunique()),
    }
    report["passed"] = (
        report["missing_values"] == 0
        and report["duplicate_invoice_ids"] == 0
        and report["dates_out_of_range"] == 0
    )
    return report


def run(path, out_csv="flagged_invoices.csv"):
    invoices = load_and_clean(path)
    quality = quality_check(invoices)
    result = find_duplicates(invoices, date_window_days=21, amount_tolerance=1.0)
    flagged = result[result["duplicate_flag"]].sort_values(["priority", "supplier", "invoice_date"])
    flagged.to_csv(out_csv, index=False)
    return {
        "quality": quality,
        "total_invoices": len(invoices),
        "flagged": len(flagged),
        "high_priority": int((flagged["priority"] == "عالية").sum()),
        "medium_priority": int((flagged["priority"] == "متوسطة").sum()),
    }
