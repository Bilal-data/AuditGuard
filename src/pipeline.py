import pandas as pd
from duplicates import find_duplicates


def load_and_clean(path):
    raw = pd.read_excel(path)
    raw["InvoiceNo"] = raw["InvoiceNo"].astype(str)
    df = raw[~raw["InvoiceNo"].str.startswith("C")]
    df = df.dropna(subset=["CustomerID"])
    df = df[df["Quantity"] > 0].copy()
    df["line_total"] = df["Quantity"] * df["UnitPrice"]

    invoices = (
        df.groupby(["InvoiceNo", "CustomerID", "InvoiceDate"], as_index=False)["line_total"]
          .sum()
          .rename(columns={
              "InvoiceNo": "invoice_id",
              "CustomerID": "supplier",
              "InvoiceDate": "invoice_date",
              "line_total": "amount",
          })
    )
    invoices["supplier"] = invoices["supplier"].astype(int).astype(str)
    invoices["amount"] = invoices["amount"].round(2)
    invoices["invoice_date"] = pd.to_datetime(invoices["invoice_date"])
    return invoices


def run(path, out_csv="flagged_invoices.csv"):
    invoices = load_and_clean(path)
    result = find_duplicates(invoices, date_window_days=21, amount_tolerance=1.0)
    flagged = result[result["duplicate_flag"]].sort_values(["priority", "supplier", "invoice_date"])
    flagged.to_csv(out_csv, index=False)
    return {
        "total_invoices": len(invoices),
        "flagged": len(flagged),
        "high_priority": int((flagged["priority"] == "عالية").sum()),
        "medium_priority": int((flagged["priority"] == "متوسطة").sum()),
    }
