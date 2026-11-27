import collections

import streamlit as st
from datetime import datetime
from src.pages.todays_route import (
    show as todays_route_page,
)
from src.components.cards import kpi_card
from src.services.data_service import load_collection_data
from src.common.formatting import format_currency
from src.services.data_service import (
    load_action_center_data,
)

from src.action_center.widgets.todays_route import (
    todays_route_widget,
)

def show():

    # -----------------------------------------
    # Load Data
    # -----------------------------------------

    collections = load_collection_data()

    summary = collections["summary"]
    aging = collections["aging"]
    customers = collections["data"]

    action_data = load_action_center_data(
        collections["data"]
    )

    # -----------------------------------------
    # Header
    # -----------------------------------------

    st.title("🏠 Business Overview")

    st.caption(
        f"Last Refreshed : {datetime.now().strftime('%d %b %Y %I:%M %p')}"
    )

    st.divider()

    todays_route_widget(
        action_data["todays_route"]
    )

    st.divider()

    # -----------------------------------------
    # KPI Cards
    # -----------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        kpi_card(
            "Outstanding",
            format_currency(summary["total_outstanding"]),
            "💰"
        )

    with col2:
        kpi_card(
            "Customers",
            f"{summary['unique_customers']:,}",
            "👥"
        )

    with col3:
        kpi_card(
            "PDC",
            format_currency(summary["total_pdc"]),
            "💳"
        )

    with col4:
        kpi_card(
            ">120 Days",
            format_currency(aging["gt_120"]),
            "⚠️"
        )

    st.divider()

    # -----------------------------------------
    # Dashboard Overview
    # -----------------------------------------

    left, right = st.columns(2)

    with left:

        st.subheader("💰 Collections Overview")

        st.info("📊 Aging Distribution Chart (Coming Next)")

    with right:

        st.subheader("📦 Inventory Overview")

        st.info("Inventory Dashboard Coming Soon")

    st.divider()

    # -----------------------------------------
    # Top Customers
    # -----------------------------------------

    st.subheader("🏆 Top Outstanding Customers")

    top_customers = (
        customers
        .sort_values("dueamt", ascending=False)
        .head(5)[
            [
                "account",
                "locality",
                "dueamt"
            ]
        ]
    )

    top_customers = top_customers.rename(
        columns={
            "account": "Customer",
            "locality": "Locality",
            "dueamt": "Outstanding"
        }
    )

    top_customers["Outstanding"] = top_customers["Outstanding"].apply(
        format_currency
    )

    st.dataframe(
        top_customers,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # -----------------------------------------
    # Activity
    # -----------------------------------------

    st.subheader("📋 Recent Activity")

    st.success("✅ Payment report loaded successfully.")