import streamlit as st

from src.common.formatting import (
    format_currency,
    risk_indicator,
)


def top_customers_table(df):
    if df.empty:

        st.info(
            "No customers found for the selected filters."
        )

        return
    display = df.copy()

    display.rename(
        columns={
            "account": "Customer",
            "locality": "Locality",
            "dueamt": "Outstanding",
        },
        inplace=True,
    )

    display["Outstanding"] = display["Outstanding"].apply(
        format_currency
    )

    display = display[
        [
            "Customer",
            "Locality",
            "Outstanding",
        ]
    ]

    st.dataframe(
        display,
        hide_index=True,
        use_container_width=True,
    )


def high_risk_table(df):
    if df.empty:

        st.success(
            "🎉 No high-priority collection accounts found."
        )

        return
    display = df.copy()

    display.rename(
        columns={
            "account": "Customer",
            "locality": "Locality",
            "dueamt": "Outstanding",
            "overdue_60_plus_pct": "60+ Days",
            "gt_120_pct": "120+ Days",
        },
        inplace=True,
    )

    display["Outstanding"] = display["Outstanding"].apply(
        format_currency
    )

    display["Priority"] = display["60+ Days"].apply(
        risk_indicator
    )

    display = display[
        [
            "Customer",
            "Locality",
            "Outstanding",
            "60+ Days",
            "120+ Days",
            "Priority",
        ]
    ]

    st.dataframe(
        display,
        hide_index=True,
        use_container_width=True,
    )