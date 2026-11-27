import streamlit as st
import pandas as pd

from src.services.sales_data_service import load_sales_data
from src.services.inventory_data_service import load_inventory_data
from src.sales.analytics.demand_forecast import calculate_demand_forecast


def format_qty(value):
    if pd.isna(value):
        return "-"
    return f"{value:,.0f}"


def format_days(value):
    if pd.isna(value):
        return "-"
    return f"{value:,.1f}"


def show_product_details(row):
    st.markdown("### 🔎 Forecast Details")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Product", row["product"])
        st.metric("Current Stock", format_qty(row["stock"]))
        st.metric("Current 60D Sales", format_qty(row["current_60d_qty"]))
        st.metric("LY 60D Sales", format_qty(row["ly_60d_qty"]))

    with col2:
        st.metric("YoY Growth", f'{row["yoy_growth"]:.1f}%')
        st.metric("LY Next 30D", format_qty(row["ly_next_30d_qty"]))
        st.metric(
            "YoY Forecast",
            format_qty(row["yoy_forecast"])
        )
        st.metric(
            "Rolling 90D Forecast",
            format_qty(row["rolling_30d_forecast"])
        )

    with col3:
        st.metric(
            "Forecast Variance",
            f'{row["forecast_variance_pct"]:.1f}%'
        )
        st.metric(
            "Selected Forecast",
            format_qty(row["selected_forecast"])
        )
        st.metric(
            "Days of Stock",
            format_days(row["days_of_stock"])
        )
        st.metric(
            "Reorder Qty",
            format_qty(row["reorder_qty"])
        )

    st.markdown("---")

    detail_df = pd.DataFrame(
        {
            "Metric": [
                "Forecast Method",
                "Forecast Confidence",
                "Stock Status",
                "Current 60D Quantity",
                "Last Year 60D Quantity",
                "YoY Growth",
                "Last Year Next 30D Quantity",
                "YoY Forecast",
                "Rolling 90D Quantity",
                "Rolling 30D Forecast",
                "Forecast Variance",
                "Selected Forecast",
                "Current Stock",
                "Days of Stock",
                "Reorder Quantity",
            ],
            "Value": [
                row["forecast_method"],
                row["forecast_confidence"],
                row["stock_status"],
                format_qty(row["current_60d_qty"]),
                format_qty(row["ly_60d_qty"]),
                f'{row["yoy_growth"]:.1f}%',
                format_qty(row["ly_next_30d_qty"]),
                format_qty(row["yoy_forecast"]),
                format_qty(row["rolling_90d_qty"]),
                format_qty(row["rolling_30d_forecast"]),
                f'{row["forecast_variance_pct"]:.1f}%',
                format_qty(row["selected_forecast"]),
                format_qty(row["stock"]),
                format_days(row["days_of_stock"]),
                format_qty(row["reorder_qty"]),
            ],
        }
    )

    st.dataframe(
        detail_df,
        use_container_width=True,
        hide_index=True,
    )


def inventory_planning_page():
    st.title("📦 Inventory Planning")
    st.caption("Demand forecast and replenishment planning")

    # ---------------------------------------------------------
    # LOAD DATA
    # ---------------------------------------------------------

    with st.spinner("Preparing inventory forecast..."):

        sales_data = load_sales_data()
        sales_df = sales_data["data"]

        inventory_data = load_inventory_data()
        inventory_df = inventory_data["data"]

        forecast_df = calculate_demand_forecast(
            sales_df=sales_df,
            inventory_df=inventory_df,
        )

    if forecast_df.empty:
        st.warning("No forecast data available.")
        return

    # ---------------------------------------------------------
    # FILTERS
    # ---------------------------------------------------------

    st.markdown("### Filters")

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        product_search = st.text_input(
            "Product",
            placeholder="Search product..."
        )

    with col2:
        stock_status_options = [
            "All",
            "Out of Stock",
            "Low Stock",
            "Adequate",
            "Excess Stock",
        ]

        selected_stock_status = st.selectbox(
            "Stock Status",
            stock_status_options,
        )

    with col3:
        forecast_methods = [
            "All"
        ] + sorted(
            forecast_df["forecast_method"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        selected_method = st.selectbox(
            "Forecast Method",
            forecast_methods,
        )

    with col4:
        confidence_options = [
            "All",
            "High",
            "Medium",
            "Low",
        ]

        selected_confidence = st.selectbox(
            "Confidence",
            confidence_options,
        )

    with col5:
        reorder_options = [
            "All",
            "Yes",
            "No",
        ]

        selected_reorder = st.selectbox(
            "Reorder Required",
            reorder_options,
        )

    # ---------------------------------------------------------
    # APPLY FILTERS
    # ---------------------------------------------------------

    filtered_df = forecast_df.copy()

    if product_search:
        filtered_df = filtered_df[
            filtered_df["product"]
            .astype(str)
            .str.contains(
                product_search,
                case=False,
                na=False,
            )
        ]

    if selected_stock_status != "All":
        filtered_df = filtered_df[
            filtered_df["stock_status"]
            == selected_stock_status
        ]

    if selected_method != "All":
        filtered_df = filtered_df[
            filtered_df["forecast_method"]
            == selected_method
        ]

    if selected_confidence != "All":
        filtered_df = filtered_df[
            filtered_df["forecast_confidence"]
            == selected_confidence
        ]

    if selected_reorder == "Yes":
        filtered_df = filtered_df[
            filtered_df["reorder_qty"] > 0
        ]

    elif selected_reorder == "No":
        filtered_df = filtered_df[
            filtered_df["reorder_qty"] <= 0
        ]

    # ---------------------------------------------------------
    # TABLE DISPLAY COLUMNS
    # ---------------------------------------------------------

    display_columns = [
        "product",
        "stock",
        "selected_forecast",
        "days_of_stock",
        "stock_status",
        "forecast_method",
        "forecast_confidence",
        "reorder_qty",
    ]

    display_df = filtered_df[display_columns].copy()

    display_df = display_df.rename(
        columns={
            "product": "Product",
            "stock": "Stock",
            "selected_forecast": "Forecast",
            "days_of_stock": "Days of Stock",
            "stock_status": "Stock Status",
            "forecast_method": "Forecast Method",
            "forecast_confidence": "Confidence",
            "reorder_qty": "Reorder Qty",
        }
    )

    # ---------------------------------------------------------
    # TABLE 1 — REORDER REQUIRED
    # ---------------------------------------------------------

    st.markdown("---")
    st.markdown("## 🚨 Reorder Required")

    reorder_df = filtered_df[
        filtered_df["reorder_qty"] > 0
    ].copy()

    reorder_display = reorder_df[display_columns].copy()

    reorder_display = reorder_display.rename(
        columns={
            "product": "Product",
            "stock": "Stock",
            "selected_forecast": "Forecast",
            "days_of_stock": "Days of Stock",
            "stock_status": "Stock Status",
            "forecast_method": "Forecast Method",
            "forecast_confidence": "Confidence",
            "reorder_qty": "Reorder Qty",
        }
    )

    if reorder_display.empty:
        st.success("No products currently require reorder.")
    else:
        st.caption(
            f"{len(reorder_display):,} products require replenishment"
        )

        st.dataframe(
            reorder_display,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Stock": st.column_config.NumberColumn(
                    format="%.0f"
                ),
                "Forecast": st.column_config.NumberColumn(
                    format="%.0f"
                ),
                "Days of Stock": st.column_config.NumberColumn(
                    format="%.1f"
                ),
                "Reorder Qty": st.column_config.NumberColumn(
                    format="%.0f"
                ),
            },
        )

    # ---------------------------------------------------------
    # TABLE 2 — ALL PRODUCT FORECASTS
    # ---------------------------------------------------------

    st.markdown("---")
    st.markdown("## 📊 All Product Forecasts")

    st.caption(
        f"Showing {len(display_df):,} of {len(forecast_df):,} products"
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Stock": st.column_config.NumberColumn(
                format="%.0f"
            ),
            "Forecast": st.column_config.NumberColumn(
                format="%.0f"
            ),
            "Days of Stock": st.column_config.NumberColumn(
                format="%.1f"
            ),
            "Reorder Qty": st.column_config.NumberColumn(
                format="%.0f"
            ),
        },
    )

    # ---------------------------------------------------------
    # PRODUCT DETAIL
    # ---------------------------------------------------------

    st.markdown("---")
    st.markdown("## 🔍 Product Forecast Details")

    if filtered_df.empty:
        st.info("No products match the selected filters.")
        return

    product_options = (
        filtered_df["product"]
        .dropna()
        .astype(str)
        .sort_values()
        .unique()
        .tolist()
    )

    selected_product = st.selectbox(
        "Select a product",
        product_options,
    )

    selected_row = filtered_df[
        filtered_df["product"].astype(str)
        == selected_product
    ]

    if not selected_row.empty:
        show_product_details(
            selected_row.iloc[0]
        )