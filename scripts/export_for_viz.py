import os
import pandas as pd

BASE = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "data",
    )
)

GOLD = os.path.join(BASE, "lake", "gold")
VIZ = os.path.join(BASE, "viz")

os.makedirs(VIZ, exist_ok=True)

files = [
    "daily_sales.parquet",
    "monthly_sales.parquet",
    "product_summary.parquet",
    "category_summary.parquet",
    "store_summary.parquet",
]

for file in files:

    parquet_file = os.path.join(GOLD, file)

    csv_file = os.path.join(
        VIZ,
        file.replace(".parquet", ".csv"),
    )

    df = pd.read_parquet(parquet_file)

    df.to_csv(csv_file, index=False)

    print(f"Exported {csv_file}")

print("\nVisualization files ready.")