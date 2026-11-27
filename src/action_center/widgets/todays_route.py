import streamlit as st

from src.common.formatting import format_currency


def todays_route_widget(route):

    st.markdown("## ⚡ Smart Action Center")

    with st.container(border=True):

        st.markdown("### 📅 Today's Route")

        if route.empty:

            st.success(
                "🎉 No customers require visits today."
            )
            return

        customers = len(route)

        outstanding = route["dueamt"].sum()

        high_priority = (
            route["overdue_60_plus_pct"] >= 90
        ).sum()

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric(
                "Customers",
                customers,
            )

        with c2:
            st.metric(
                "Outstanding",
                format_currency(outstanding),
            )

        with c3:
            st.metric(
                "High Priority",
                high_priority,
            )

        st.button(
            "📅 Open Today's Route",
            use_container_width=True,
        )