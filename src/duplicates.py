import pandas as pd


def find_duplicates(df, date_window_days=21, amount_tolerance=1.0, high_priority_days=7):
    """يرجع الداتا مع ثلاثة أعمدة:
    duplicate_flag: True إذا عندها تكرار محتمل
    priority: عالية (تكرار في 7 أيام)، متوسطة (من 8 لـ21 يوم)، أو فارغ
    tier: قوية (نفس السلة + فرق أقل من 24 ساعة)، ضعيفة (المبلغ والتاريخ فقط)، أو فارغ
    """
    df = df.copy()

    # تنظيف
    df["supplier"] = df["supplier"].str.strip().str.lower()
    df["amount"] = df["amount"].round(2)
    df["invoice_date"] = pd.to_datetime(df["invoice_date"])

    # نقارن كل زوج بنفس المورد
    pairs = df.merge(df, on="supplier", suffixes=("", "_other"))
    pairs = pairs[pairs["invoice_id"] < pairs["invoice_id_other"]].copy()

    # فرق الأيام والساعات بين الفاتورتين
    pairs["gap_days"] = (pairs["invoice_date"] - pairs["invoice_date_other"]).abs().dt.days
    pairs["gap_hours"] = (pairs["invoice_date"] - pairs["invoice_date_other"]).abs().dt.total_seconds() / 3600

    same_amount = (pairs["amount"] - pairs["amount_other"]).abs() <= amount_tolerance
    same_window = pairs["gap_days"] <= date_window_days
    pairs = pairs[same_amount & same_window]

    # كل الأزواج المكررة
    all_ids = set(pairs["invoice_id"]) | set(pairs["invoice_id_other"])

    # الأزواج القريبة جداً (أولوية عالية)
    high = pairs[pairs["gap_days"] <= high_priority_days]
    high_ids = set(high["invoice_id"]) | set(high["invoice_id_other"])

    # الطبقة القوية: نفس السلة (نفس السلع والكميات) + فرق أقل من 24 ساعة
    if "basket" in pairs.columns:
        same_basket = pairs["basket"] == pairs["basket_other"]
    else:
        same_basket = pd.Series(False, index=pairs.index)
    strong = pairs[same_basket & (pairs["gap_hours"] <= 24)]
    strong_ids = set(strong["invoice_id"]) | set(strong["invoice_id_other"])

    df["duplicate_flag"] = df["invoice_id"].isin(all_ids)
    df["priority"] = ""
    df.loc[df["duplicate_flag"], "priority"] = "متوسطة"
    df.loc[df["invoice_id"].isin(high_ids), "priority"] = "عالية"

    df["tier"] = ""
    df.loc[df["duplicate_flag"], "tier"] = "ضعيفة"
    df.loc[df["invoice_id"].isin(strong_ids), "tier"] = "قوية"

    return df
