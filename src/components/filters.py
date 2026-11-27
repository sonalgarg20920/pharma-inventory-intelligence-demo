import streamlit as st


def collection_filters(df):

    if "reset_filters" not in st.session_state:
        st.session_state.reset_filters = False

    if st.session_state.reset_filters:

        st.session_state.locality = "All"
        st.session_state.customer = "All"
        st.session_state.bucket = "All"

        st.session_state.reset_filters = False

    col1, col2, col3, col4 = st.columns([3,3,3,1])

    # ---------------- Locality ----------------

    with col1:

        localities = ["All"] + sorted(
            df["locality"].dropna().unique().tolist()
        )

        locality = st.selectbox(
            "📍 Locality",
            localities,
            key="locality"
        )

    # ---------------- Customer ----------------

    with col2:

        customer_df = df.copy()

        if locality != "All":
            customer_df = customer_df[
                customer_df["locality"] == locality
            ]

        customers = ["All"] + sorted(
            customer_df["account"].dropna().unique().tolist()
        )

        if (
            st.session_state.get("customer", "All")
            not in customers
        ):
            st.session_state.customer = "All"

        customer = st.selectbox(
            "👤 Customer",
            customers,
            key="customer"
        )

    # ---------------- Aging ----------------

    with col3:

        bucket = st.selectbox(
            "⏳ Aging Bucket",
            [
                "All",
                "0-30 Days",
                "30-60 Days",
                "60-90 Days",
                "90-120 Days",
                ">120 Days"
            ],
            key="bucket"
        )

    # ---------------- Reset ----------------

    with col4:

        st.write("")

        st.write("")

        if st.button("Reset"):

            st.session_state.reset_filters = True

            st.rerun()

    return {
        "locality": locality,
        "customer": customer,
        "bucket": bucket,
    }