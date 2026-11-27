from src.services.sales_data_service import load_sales_data
import pandas as pd


# =========================================================
# LOAD SALES
# =========================================================

sales_data = load_sales_data()
sales_df = sales_data["data"].copy()


# =========================================================
# NUMERIC CONVERSION
# =========================================================

columns = [
    "qtyunit1",
    "amount",
    "sale_rate",
    "purchase_rate",
    "cost_rate",
    "rate",
    "margin",
]

for col in columns:
    sales_df[col] = pd.to_numeric(
        sales_df[col],
        errors="coerce"
    ).fillna(0)


# =========================================================
# CALCULATIONS
# =========================================================

sales_df["calc_margin_1"] = (
    (sales_df["sale_rate"] - sales_df["cost_rate"])
    * sales_df["qtyunit1"]
)

sales_df["calc_margin_2"] = (
    sales_df["amount"]
    - (
        sales_df["cost_rate"]
        * sales_df["qtyunit1"]
    )
)

sales_df["calc_margin_3"] = (
    sales_df["amount"]
    - (
        sales_df["purchase_rate"]
        * sales_df["qtyunit1"]
    )
)


# =========================================================
# SAMPLE ROWS
# =========================================================

sample = sales_df[
    [
        "product",
        "qtyunit1",
        "amount",
        "sale_rate",
        "purchase_rate",
        "cost_rate",
        "rate",
        "margin",
        "calc_margin_1",
        "calc_margin_2",
        "calc_margin_3",
    ]
].head(30)


print("\n")
print("=" * 120)
print("MARGIN VALIDATION")
print("=" * 120)

print(
    sample.to_string(index=False)
)


# =========================================================
# CORRELATION / DIFFERENCE CHECK
# =========================================================

print("\n")
print("=" * 120)
print("COMPARISON WITH ERP MARGIN")
print("=" * 120)

for calc_col in [
    "calc_margin_1",
    "calc_margin_2",
    "calc_margin_3",
]:

    difference = (
        sales_df[calc_col]
        - sales_df["margin"]
    ).abs()

    print(
        f"\n{calc_col}"
    )

    print(
        "Average absolute difference:",
        difference.mean()
    )

    print(
        "Median absolute difference:",
        difference.median()
    )

    print(
        "Rows within ₹1:",
        (difference <= 1).mean() * 100,
        "%"
    )