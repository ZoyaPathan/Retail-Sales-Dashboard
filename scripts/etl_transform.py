import os
import pandas as pd

BASE = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "data",
    )
)

SILVER = os.path.join(
    BASE,
    "lake",
    "silver",
    "transactions_silver.parquet",
)

GOLD = os.path.join(
    BASE,
    "lake",
    "gold",
)

os.makedirs(GOLD, exist_ok=True)

df = pd.read_parquet(SILVER)

df["transaction_ts"] = pd.to_datetime(df["transaction_ts"])

df["date"] = df["transaction_ts"].dt.date
df["month"] = df["transaction_ts"].dt.to_period("M").astype(str)

# --------------------------
# Daily Sales
# --------------------------

daily = (
    df.groupby("date")
    .agg(
        total_revenue=("total_amount", "sum"),
        txn_count=("transaction_id", "nunique"),
        avg_ticket=("total_amount", "mean"),
        units_sold=("quantity", "sum"),
    )
    .reset_index()
)

daily.to_parquet(
    os.path.join(GOLD, "daily_sales.parquet"),
    index=False,
)

# --------------------------
# Monthly Sales
# --------------------------

monthly = (
    df.groupby("month")
    .agg(
        total_revenue=("total_amount", "sum"),
        txn_count=("transaction_id", "nunique"),
        avg_ticket=("total_amount", "mean"),
        units_sold=("quantity", "sum"),
    )
    .reset_index()
)

monthly.to_parquet(
    os.path.join(GOLD, "monthly_sales.parquet"),
    index=False,
)

# --------------------------
# Product Summary
# --------------------------

product = (
    df.groupby(
        [
            "sku",
            "product_name",
            "category",
        ]
    )
    .agg(
        units_sold=("quantity", "sum"),
        revenue=("total_amount", "sum"),
    )
    .reset_index()
)

product.to_parquet(
    os.path.join(GOLD, "product_summary.parquet"),
    index=False,
)

# --------------------------
# Category Summary
# --------------------------

category = (
    df.groupby("category")
    .agg(
        units_sold=("quantity", "sum"),
        revenue=("total_amount", "sum"),
    )
    .reset_index()
)

category.to_parquet(
    os.path.join(GOLD, "category_summary.parquet"),
    index=False,
)

# --------------------------
# Store Summary
# --------------------------

store = (
    df.groupby("store")
    .agg(
        units_sold=("quantity", "sum"),
        revenue=("total_amount", "sum"),
    )
    .reset_index()
)

store.to_parquet(
    os.path.join(GOLD, "store_summary.parquet"),
    index=False,
)

print("\nGold Layer Created Successfully!\n")

print(os.listdir(GOLD))