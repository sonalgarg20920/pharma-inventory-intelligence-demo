import streamlit as st

from src.common.formatting import format_currency


def today_route_card(route):

    st.markdown("### 📅 Today's Collection Route")

    if route["customers"] == 0:

        st.success("🎉 No collection visits planned today.")

        return

    c1, c2 = st.columns(2)

    with c1:

        st.metric(
            "Customers",
            route["customers"]
        )

        st.metric(
            "Outstanding",
            format_currency(
                route["outstanding"]
            )
        )

    with c2:

        st.metric(
            "120+ Days",
            format_currency(
                route["overdue_gt_120"]
            )
        )

        st.metric(
            "PDC",
            format_currency(
                route["pdc"]
            )
        )