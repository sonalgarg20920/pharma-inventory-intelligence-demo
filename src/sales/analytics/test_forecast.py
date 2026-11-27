from src.services.sales_data_service import load_sales_data
from src.services.inventory_data_service import load_inventory_data

from src.sales.analytics.demand_forecast import (
    calculate_demand_forecast
)


# ============================================================
# LOAD SALES DATA
# ============================================================

sales_data = load_sales_data()

sales_df = sales_data["data"]

print("\n========================================")
print("SALES DATA")
print("========================================")
print("Rows:", len(sales_df))
print("Columns:", sales_df.columns.tolist())


# ============================================================
# LOAD INVENTORY DATA
# ============================================================

inventory_data = load_inventory_data()

inventory_df = inventory_data["data"]

print("\n========================================")
print("INVENTORY DATA")
print("========================================")
print("Rows:", len(inventory_df))
print("Columns:", inventory_df.columns.tolist())


# ============================================================
# BASIC CHECKS
# ============================================================

print("\n========================================")
print("BASIC CHECKS")
print("========================================")

print(
    "Sales date range:",
    sales_df["entry_date"].min(),
    "to",
    sales_df["entry_date"].max()
)

print(
    "Sales products:",
    sales_df["product"].nunique()
)

print(
    "Inventory products:",
    inventory_df["product"].nunique()
)

print(
    "Sales product keys:",
    sales_df["product_key"].nunique()
)

print(
    "Inventory product keys:",
    inventory_df["product_key"].nunique()
)


# ============================================================
# CREATE FORECAST
# ============================================================

forecast_df = calculate_demand_forecast(
    sales_df=sales_df,
    inventory_df=inventory_df
)


# ============================================================
# FORECAST SUMMARY
# ============================================================

print("\n========================================")
print("FORECAST SUMMARY")
print("========================================")

print("Total products:", len(forecast_df))

print(
    "Products requiring reorder:",
    (forecast_df["reorder_qty"] > 0).sum()
)

print(
    "Products with zero inventory:",
    (forecast_df["stock"] == 0).sum()
)


# ============================================================
# AZICIP TEST
# ============================================================

azicip = forecast_df[
    forecast_df["product"].str.contains(
        "AZICIP 500MG 3'T",
        case=False,
        na=False
    )
]


print("\n========================================")
print("AZICIP FORECAST")
print("========================================\n")


columns_to_show = [
    "product",
    "stock",
    "current_60d_qty",
    "ly_60d_qty",
    "ly_next_30d_qty",
    "rolling_90d_qty",
    "rolling_30d_forecast",
    "yoy_growth",
    "yoy_forecast",
    "forecast_variance_pct",
    "selected_forecast",
    "forecast_method",
    "forecast_confidence",
    "days_of_stock",
    "stock_status",
    "reorder_qty"
    
]


print(
    azicip[
        columns_to_show
    ].to_string(index=False)
)

# ============================================================
# STOCK STATUS SUMMARY
# ============================================================

print("\n========================================")
print("STOCK STATUS SUMMARY")
print("========================================")

print(
    forecast_df["stock_status"]
    .value_counts()
)


# ============================================================
# FORECAST CONFIDENCE SUMMARY
# ============================================================

print("\n========================================")
print("FORECAST CONFIDENCE SUMMARY")
print("========================================")

print(
    forecast_df["forecast_confidence"]
    .value_counts()
)


# ============================================================
# FORECAST METHOD SUMMARY
# ============================================================

print("\n========================================")
print("FORECAST METHOD SUMMARY")
print("========================================")

print(
    forecast_df["forecast_method"]
    .value_counts()
)