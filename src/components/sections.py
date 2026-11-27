import streamlit as st

from src.components.route_card import today_route_card
from src.components.cards import kpi_card
from src.common.formatting import format_currency
from src.components.charts import (
    aging_donut,
    locality_bar,
)

from src.components.tables import (
    top_customers_table,
    high_risk_table,
)

def today_route_section(data):

    today_route_card(
        data["today_route"]
    )

    
def collection_kpis(data):

    summary = data["summary"]

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        kpi_card(
            "Outstanding",
            format_currency(
    summary["total_outstanding"]
),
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
            "Net Receivable",
            format_currency(summary["total_net_receivable"]),
            "📈"
        )


def aging_section(data):

    st.markdown("### 📊 Aging Distribution")

    aging_donut(data["aging"])


def locality_section(data):

    st.markdown("### 📍 Outstanding by Locality")

    locality_bar(data["locality"])


def top_customers_section(data):

    st.markdown("### 👥 Top Outstanding Customers")

    top_customers_table(data["top_customers"])


def high_risk_section(data):

    st.markdown("### 🚨 Collection Priority")
    st.caption(
        "Customers with ≥80% receivables older than 60 days"
    )

    high_risk_table(data["high_risk"])