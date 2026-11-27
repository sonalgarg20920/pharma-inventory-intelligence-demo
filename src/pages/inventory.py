import streamlit as st
import plotly.express as px
import pandas as pd

from src.services.inventory_data_service import (
    load_inventory_data,
)


def show():

    st.title("📦 Inventory")

    st.caption(
        "Inventory health and expiry risk overview"
    )

    st.divider()

    # =========================================================
    # LOAD INVENTORY
    # =========================================================

    data = load_inventory_data()

    summary = data["summary"]

    inventory_df = data["data"].copy()

    # Make sure numeric columns are numeric
    inventory_df["stock"] = pd.to_numeric(
        inventory_df["stock"],
        errors="coerce"
    ).fillna(0)

    inventory_df["stock_value"] = pd.to_numeric(
        inventory_df["stock_value"],
        errors="coerce"
    ).fillna(0)

    # =========================================================
    # KPI CARDS
    # =========================================================

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Inventory",
            f"₹{summary['total_inventory']:,.0f}"
        )

    with col2:
        st.metric(
            "Risk Inventory",
            f"₹{summary['risk_inventory']:,.0f}",
            help="Inventory expiring within 60 days"
        )

    with col3:
        st.metric(
            "Risk Inventory %",
            f"{summary['risk_percentage']:.1f}%"
        )

    st.divider()

    # =========================================================
    # EXPIRY RISK DISTRIBUTION
    # =========================================================

    st.subheader("📊 Expiry Risk Distribution")

    bucket_order = [
        "<30 Days",
        "30-60 Days",
        "60-90 Days",
        "90-120 Days",
        "120-150 Days",
        "150+ Days",
    ]

    risk_df = (
        inventory_df
        .groupby("expiry_bucket")["stock_value"]
        .sum()
        .reindex(bucket_order, fill_value=0)
        .reset_index()
    )

    total_risk_value = risk_df["stock_value"].sum()

    if total_risk_value > 0:

        risk_df["percentage"] = (
            risk_df["stock_value"]
            / total_risk_value
        ) * 100

    else:

        risk_df["percentage"] = 0

    fig = px.bar(
        risk_df,
        x="expiry_bucket",
        y="percentage",
        text=risk_df["percentage"].apply(
            lambda x: f"{x:.1f}%"
        ),
        category_orders={
            "expiry_bucket": bucket_order
        },
    )

    fig.update_traces(
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title="Expiry Window",
        yaxis_title="Inventory Value (%)",
        yaxis_ticksuffix="%",
        showlegend=False,
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()

    # =========================================================
    # INVENTORY PRODUCT EXPLORER
    # =========================================================

    st.subheader("🔎 Inventory Product Explorer")

    # =========================================================
    # FILTERS
    # =========================================================

    with st.container(border=True):

        st.markdown("##### Filters")

        col1, col2, col3 = st.columns(3)

        # -----------------------------------------------------
        # EXPIRY BUCKET - MULTI SELECT
        # -----------------------------------------------------

        with col1:

            bucket_options = [
                "<30 Days",
                "30-60 Days",
                "60-90 Days",
                "90-120 Days",
                "120-150 Days",
                "150+ Days",
            ]

            selected_buckets = st.multiselect(
                "⏳ Expiry Bucket",
                options=bucket_options,
                default=None,
                placeholder="Select one or more expiry buckets",
                key="inventory_expiry_bucket",
            )

        # -----------------------------------------------------
        # MARKETING GROUP - MULTI SELECT
        # -----------------------------------------------------

        with col2:

            group_options = sorted(
                inventory_df[
                    "marketing_group"
                ]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            selected_groups = st.multiselect(
                "🏢 Marketing Group",
                options=group_options,
                default=None,
                placeholder="Select one or more groups",
                key="inventory_marketing_group",
            )

        # -----------------------------------------------------
        # CATEGORY - MULTI SELECT
        # -----------------------------------------------------

        with col3:

            category_options = sorted(
                inventory_df[
                    "category"
                ]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            selected_categories = st.multiselect(
                "💊 Category",
                options=category_options,
                default=None,
                placeholder="Select one or more categories",
                key="inventory_category",
            )

        # -----------------------------------------------------
        # STOCK RANGE
        # -----------------------------------------------------

        st.markdown("##### 📦 Stock Range")

        max_stock = int(
            inventory_df["stock"].max()
        )

        if max_stock > 0:

            stock_range = st.slider(
                "Select stock range",
                min_value=0,
                max_value=max_stock,
                value=(0, max_stock),
                step=1,
                format="%d",
                key="inventory_stock_range",
            )

        else:

            stock_range = (0, 0)

            st.info(
                "No stock quantity available."
            )

        st.caption(
            f"Showing stock from "
            f"{stock_range[0]:,} to "
            f"{stock_range[1]:,} units"
        )

    # =========================================================
    # SEARCH
    # =========================================================

    search_term = st.text_input(
        "🔍 Search Product",
        placeholder="Search by product name...",
        key="inventory_product_search",
    )

    # =========================================================
    # APPLY FILTERS
    # =========================================================

    filtered_products = inventory_df.copy()

    # ---------------------------------------------------------
    # Expiry Bucket
    # ---------------------------------------------------------

    if selected_buckets:

        filtered_products = filtered_products[
            filtered_products[
                "expiry_bucket"
            ].isin(selected_buckets)
        ]

    # ---------------------------------------------------------
    # Marketing Group
    # ---------------------------------------------------------

    if selected_groups:

        filtered_products = filtered_products[
            filtered_products[
                "marketing_group"
            ].isin(selected_groups)
        ]

    # ---------------------------------------------------------
    # Category
    # ---------------------------------------------------------

    if selected_categories:

        filtered_products = filtered_products[
            filtered_products[
                "category"
            ].isin(selected_categories)
        ]

    # ---------------------------------------------------------
    # Stock Range
    # ---------------------------------------------------------

    filtered_products = filtered_products[
        filtered_products["stock"].between(
            stock_range[0],
            stock_range[1]
        )
    ]

    # ---------------------------------------------------------
    # Product Search
    # ---------------------------------------------------------

    if search_term:

        filtered_products = filtered_products[
            filtered_products[
                "product"
            ]
            .astype(str)
            .str.contains(
                search_term,
                case=False,
                na=False,
            )
        ]

    # =========================================================
    # SORT
    # =========================================================

    filtered_products = filtered_products.sort_values(
        "stock_value",
        ascending=False,
    )

    # =========================================================
    # FILTERED SUMMARY
    # =========================================================

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Products",
            f"{len(filtered_products):,}",
        )

    with col2:
        st.metric(
            "Stock Value",
            f"₹{filtered_products['stock_value'].sum():,.0f}",
        )

    with col3:
        st.metric(
            "Units",
            f"{filtered_products['stock'].sum():,.0f}",
        )

    # =========================================================
    # DISPLAY TABLE
    # =========================================================

    display_columns = [
        "product",
        "marketing_group",
        "category",
        "stock",
        "stock_value",
        "days_to_expiry",
        "expiry_bucket",
        "expirydate",
    ]

    display = filtered_products[
        [
            col
            for col in display_columns
            if col in filtered_products.columns
        ]
    ].copy()

    display.rename(
        columns={
            "product": "Product",
            "marketing_group": "Marketing Group",
            "category": "Category",
            "stock": "Stock",
            "stock_value": "Stock Value",
            "days_to_expiry": "Days to Expiry",
            "expiry_bucket": "Expiry Bucket",
            "expirydate": "Expiry Date",
        },
        inplace=True,
    )

    # Format Stock Value
    display["Stock Value"] = display[
        "Stock Value"
    ].apply(
        lambda x: f"₹{x:,.0f}"
    )

    # Format Expiry Date
    display["Expiry Date"] = pd.to_datetime(
        display["Expiry Date"],
        errors="coerce",
    ).dt.strftime("%d %b %Y")

    st.dataframe(
        display,
        hide_index=True,
        use_container_width=True,
    )

    # =========================================================
    # DOWNLOAD
    # =========================================================

    csv = filtered_products.to_csv(
        index=False
    )

    st.download_button(
        label="📥 Download Filtered Inventory",
        data=csv,
        file_name="filtered_inventory.csv",
        mime="text/csv",
    )