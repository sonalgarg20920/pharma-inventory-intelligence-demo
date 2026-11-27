import pandas as pd


# ============================================================
# FORECAST PERIOD
# ============================================================

def get_forecast_dates(sales_df):
    """
    Determine the latest sales date and create:
    - Current 60D period
    - Last Year same 60D period
    - Last Year next 30D reference period
    - Current rolling 90D period
    - Current next 30D forecast period
    """

    latest_date = sales_df["entry_date"].max()

    # Current 60 days
    current_60d_end = latest_date
    current_60d_start = latest_date - pd.Timedelta(days=59)

    # Last year same 60 days
    ly_60d_end = current_60d_end - pd.DateOffset(years=1)
    ly_60d_start = current_60d_start - pd.DateOffset(years=1)

    # Next 30 days after latest sales date
    forecast_start = latest_date + pd.Timedelta(days=1)
    forecast_end = latest_date + pd.Timedelta(days=30)

    # Last year's corresponding next 30 days
    ly_forecast_start = forecast_start - pd.DateOffset(years=1)
    ly_forecast_end = forecast_end - pd.DateOffset(years=1)

    # Current rolling 90 days
    rolling_90d_start = latest_date - pd.Timedelta(days=89)

    return {
        "latest_date": latest_date,
        "current_60d_start": current_60d_start,
        "current_60d_end": current_60d_end,
        "ly_60d_start": ly_60d_start,
        "ly_60d_end": ly_60d_end,
        "forecast_start": forecast_start,
        "forecast_end": forecast_end,
        "ly_forecast_start": ly_forecast_start,
        "ly_forecast_end": ly_forecast_end,
        "rolling_90d_start": rolling_90d_start,
    }


# ============================================================
# SALES + INVENTORY JOIN
# ============================================================

def join_sales_to_inventory(sales_df, inventory_df):
    """
    Sales is the base dataset.

    Left join inventory using product_key.

    If a sales SKU does not exist in inventory,
    current stock is assigned as 0.

    Inventory-only products are intentionally excluded
    for now.
    """

    inventory_by_product = (
        inventory_df
        .groupby("product_key", as_index=False)
        .agg(
            stock=("stock", "sum")
        )
    )

    sales_with_inventory = sales_df.merge(
        inventory_by_product,
        on="product_key",
        how="left"
    )

    sales_with_inventory["stock"] = (
        pd.to_numeric(
            sales_with_inventory["stock"],
            errors="coerce"
        )
        .fillna(0)
    )

    return sales_with_inventory


# ============================================================
# FORECAST CALCULATION
# ============================================================

def calculate_demand_forecast(
    sales_df,
    inventory_df
):
    """
    Calculate product-level 30-day demand forecast.

    Method:

    1. Current 60D demand
    2. Last year's same 60D demand
    3. Last year's corresponding next 30D demand
    4. Current rolling 90D demand
    5. YoY-adjusted forecast
    6. Rolling 90D forecast
    7. Compare the two forecasts
    8. Select final forecast
    9. Compare forecast with current stock
    """

    # --------------------------------------------------------
    # Join sales to inventory
    # --------------------------------------------------------

    sales_df = join_sales_to_inventory(
        sales_df,
        inventory_df
    )

    # --------------------------------------------------------
    # Get dates
    # --------------------------------------------------------

    dates = get_forecast_dates(sales_df)

    latest_date = dates["latest_date"]

    # --------------------------------------------------------
    # Define periods
    # --------------------------------------------------------

    current_60d = sales_df[
        (sales_df["entry_date"] >= dates["current_60d_start"]) &
        (sales_df["entry_date"] <= dates["current_60d_end"])
    ]

    ly_60d = sales_df[
        (sales_df["entry_date"] >= dates["ly_60d_start"]) &
        (sales_df["entry_date"] <= dates["ly_60d_end"])
    ]

    ly_next_30d = sales_df[
        (sales_df["entry_date"] >= dates["ly_forecast_start"]) &
        (sales_df["entry_date"] <= dates["ly_forecast_end"])
    ]

    rolling_90d = sales_df[
        (sales_df["entry_date"] >= dates["rolling_90d_start"]) &
        (sales_df["entry_date"] <= latest_date)
    ]

    # --------------------------------------------------------
    # Aggregate current 60D
    # --------------------------------------------------------

    current_60d_qty = (
        current_60d
        .groupby("product_key")["qtyunit1"]
        .sum()
        .rename("current_60d_qty")
    )

    # --------------------------------------------------------
    # Aggregate LY 60D
    # --------------------------------------------------------

    ly_60d_qty = (
        ly_60d
        .groupby("product_key")["qtyunit1"]
        .sum()
        .rename("ly_60d_qty")
    )

    # --------------------------------------------------------
    # Aggregate LY next 30D
    # --------------------------------------------------------

    ly_next_30d_qty = (
        ly_next_30d
        .groupby("product_key")["qtyunit1"]
        .sum()
        .rename("ly_next_30d_qty")
    )

    # --------------------------------------------------------
    # Aggregate current rolling 90D
    # --------------------------------------------------------

    rolling_90d_qty = (
        rolling_90d
        .groupby("product_key")["qtyunit1"]
        .sum()
        .rename("rolling_90d_qty")
    )

    # --------------------------------------------------------
    # Product master
    # --------------------------------------------------------

    products = (
        sales_df[
            [
                "product_key",
                "product"
            ]
        ]
        .drop_duplicates("product_key")
        .set_index("product_key")
    )

    # --------------------------------------------------------
    # Current stock
    # --------------------------------------------------------

    current_stock = (
        sales_df[
            [
                "product_key",
                "stock"
            ]
        ]
        .drop_duplicates("product_key")
        .set_index("product_key")
    )

    # --------------------------------------------------------
    # Combine everything
    # --------------------------------------------------------

    forecast_df = products.join(
        current_stock,
        how="left"
    )

    forecast_df = forecast_df.join(
        current_60d_qty,
        how="left"
    )

    forecast_df = forecast_df.join(
        ly_60d_qty,
        how="left"
    )

    forecast_df = forecast_df.join(
        ly_next_30d_qty,
        how="left"
    )

    forecast_df = forecast_df.join(
        rolling_90d_qty,
        how="left"
    )

    # --------------------------------------------------------
    # Missing demand = 0
    # --------------------------------------------------------

    demand_columns = [
        "current_60d_qty",
        "ly_60d_qty",
        "ly_next_30d_qty",
        "rolling_90d_qty"
    ]

    for column in demand_columns:
        forecast_df[column] = (
            forecast_df[column]
            .fillna(0)
        )

    forecast_df["stock"] = (
        forecast_df["stock"]
        .fillna(0)
    )

    # --------------------------------------------------------
    # Rolling 90D → 30D forecast
    # --------------------------------------------------------

    forecast_df["rolling_30d_forecast"] = (
        forecast_df["rolling_90d_qty"] / 3
    )

    # --------------------------------------------------------
    # YoY growth
    # --------------------------------------------------------

    forecast_df["yoy_growth"] = 0.0

    valid_ly = forecast_df["ly_60d_qty"] > 0

    forecast_df.loc[valid_ly, "yoy_growth"] = (
        forecast_df.loc[valid_ly, "current_60d_qty"]
        /
        forecast_df.loc[valid_ly, "ly_60d_qty"]
        - 1
    )

    # --------------------------------------------------------
    # YoY forecast
    # --------------------------------------------------------

    forecast_df["yoy_forecast"] = 0.0

    forecast_df.loc[valid_ly, "yoy_forecast"] = (
        forecast_df.loc[valid_ly, "ly_next_30d_qty"]
        *
        (
            1 +
            forecast_df.loc[valid_ly, "yoy_growth"]
        )
    )

    # --------------------------------------------------------
    # Forecast variance
    # --------------------------------------------------------

    forecast_df["forecast_variance_pct"] = 0.0

    valid_rolling = (
        forecast_df["rolling_30d_forecast"] > 0
    )

    forecast_df.loc[valid_rolling, "forecast_variance_pct"] = (
        (
            forecast_df.loc[valid_rolling, "yoy_forecast"]
            -
            forecast_df.loc[valid_rolling, "rolling_30d_forecast"]
        ).abs()
        /
        forecast_df.loc[valid_rolling, "rolling_30d_forecast"]
        * 100
    )

    # --------------------------------------------------------
    # Select forecast
    # --------------------------------------------------------

    forecast_df["selected_forecast"] = (
        forecast_df["rolling_30d_forecast"]
    )

    forecast_df["forecast_method"] = (
        "Rolling 90D"
    )

    forecast_df["forecast_confidence"] = (
        "Medium"
    )

    # --------------------------------------------------------
    # LY 60D = 0
    # Use rolling 90D
    # --------------------------------------------------------

    no_ly_history = (
        forecast_df["ly_60d_qty"] <= 0
    )

    forecast_df.loc[
        no_ly_history,
        "selected_forecast"
    ] = forecast_df.loc[
        no_ly_history,
        "rolling_30d_forecast"
    ]

    forecast_df.loc[
        no_ly_history,
        "forecast_method"
    ] = "Rolling 90D - No LY History"

    forecast_df.loc[
        no_ly_history,
        "forecast_confidence"
    ] = "Medium"

    # --------------------------------------------------------
    # LY 60D > 0
    # Variance < 20% → YoY
    # High confidence
    # --------------------------------------------------------

    low_variance = (
        valid_ly &
        (forecast_df["forecast_variance_pct"] < 20)
    )

    forecast_df.loc[
        low_variance,
        "selected_forecast"
    ] = forecast_df.loc[
        low_variance,
        "yoy_forecast"
    ]

    forecast_df.loc[
        low_variance,
        "forecast_method"
    ] = "YoY"

    forecast_df.loc[
        low_variance,
        "forecast_confidence"
    ] = "High"

    # --------------------------------------------------------
    # Variance 20%–50% → YoY
    # Medium confidence
    # --------------------------------------------------------

    medium_variance = (
        valid_ly &
        (forecast_df["forecast_variance_pct"] >= 20) &
        (forecast_df["forecast_variance_pct"] <= 50)
    )

    forecast_df.loc[
        medium_variance,
        "selected_forecast"
    ] = forecast_df.loc[
        medium_variance,
        "yoy_forecast"
    ]

    forecast_df.loc[
        medium_variance,
        "forecast_method"
    ] = "YoY"

    forecast_df.loc[
        medium_variance,
        "forecast_confidence"
    ] = "Medium"

    # --------------------------------------------------------
    # Variance > 50% → Rolling 90D
    # Low confidence
    # --------------------------------------------------------

    high_variance = (
        valid_ly &
        (forecast_df["forecast_variance_pct"] > 50)
    )

    forecast_df.loc[
        high_variance,
        "selected_forecast"
    ] = forecast_df.loc[
        high_variance,
        "rolling_30d_forecast"
    ]

    forecast_df.loc[
        high_variance,
        "forecast_method"
    ] = "Rolling 90D - High Forecast Variance"

    forecast_df.loc[
        high_variance,
        "forecast_confidence"
    ] = "Low"

    # --------------------------------------------------------
    # Days of Stock
    # --------------------------------------------------------

    forecast_df["days_of_stock"] = 0.0

    valid_forecast = (
        forecast_df["selected_forecast"] > 0
    )

    forecast_df.loc[
        valid_forecast,
        "days_of_stock"
    ] = (
        forecast_df.loc[
            valid_forecast,
            "stock"
        ]
        * 30
        /
        forecast_df.loc[
            valid_forecast,
            "selected_forecast"
        ]
    )

    # --------------------------------------------------------
    # Stock status
    # --------------------------------------------------------

    forecast_df["stock_status"] = "Adequate"

    forecast_df.loc[
        forecast_df["stock"] <= 0,
        "stock_status"
    ] = "Out of Stock"

    forecast_df.loc[
        (forecast_df["stock"] > 0) &
        (forecast_df["days_of_stock"] < 30),
        "stock_status"
    ] = "Low Stock"

    forecast_df.loc[
        forecast_df["days_of_stock"] > 90,
        "stock_status"
    ] = "Excess Stock"

    # --------------------------------------------------------
    # Recommended reorder
    # --------------------------------------------------------

    forecast_df["reorder_qty"] = (
        forecast_df["selected_forecast"]
        -
        forecast_df["stock"]
    ).clip(lower=0)

    # --------------------------------------------------------
    # Stock surplus / deficit
    # --------------------------------------------------------

    forecast_df["stock_surplus_deficit"] = (
        forecast_df["stock"]
        -
        forecast_df["selected_forecast"]
    )

    # --------------------------------------------------------
    # Round quantities
    # --------------------------------------------------------

    quantity_columns = [
        "stock",
        "current_60d_qty",
        "ly_60d_qty",
        "ly_next_30d_qty",
        "rolling_90d_qty",
        "rolling_30d_forecast",
        "yoy_forecast",
        "selected_forecast",
        "reorder_qty",
        "stock_surplus_deficit"
    ]

    for column in quantity_columns:
        forecast_df[column] = (
            forecast_df[column]
            .round(1)
        )

    # --------------------------------------------------------
    # Round days of stock
    # --------------------------------------------------------

    forecast_df["days_of_stock"] = (
        forecast_df["days_of_stock"]
        .round(1)
    )

    # --------------------------------------------------------
    # Round YoY growth
    # --------------------------------------------------------

    forecast_df["yoy_growth"] = (
        forecast_df["yoy_growth"]
        .mul(100)
        .round(1)
    )

    # --------------------------------------------------------
    # Round forecast variance
    # --------------------------------------------------------

    forecast_df["forecast_variance_pct"] = (
        forecast_df["forecast_variance_pct"]
        .round(1)
    )

    # --------------------------------------------------------
    # Reset index
    # --------------------------------------------------------

    forecast_df = (
        forecast_df
        .reset_index()
    )

    return forecast_df