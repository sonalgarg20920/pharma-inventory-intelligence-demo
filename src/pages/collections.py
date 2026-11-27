import streamlit as st

from src.services.data_service import (
    load_collection_data,
    build_collection_dashboard,
)

from src.collections.utils.filtering import (
    apply_collection_filters,
)

from src.components.filters import (
    collection_filters,
)

from src.components.sections import (
    collection_kpis,
    aging_section,
    locality_section,
    top_customers_section,
    high_risk_section,
)


def show():

    # ===============================
    # Load Raw Data
    # ===============================

    raw_data = load_collection_data()

    st.title("💰 Collections Dashboard")

    # ===============================
    # Filters
    # ===============================

    with st.container(border=True):

        st.subheader("🔍 Filters")

        filters = collection_filters(
            raw_data["data"]
        )

    # ===============================
    # Apply Filters
    # ===============================

    filtered_df = apply_collection_filters(
        raw_data["data"],
        filters,
    )

    # ===============================
    # Recalculate Dashboard
    # ===============================

    data = build_collection_dashboard(
        filtered_df
    )

    # ===============================
    # KPI Cards
    # ===============================

    st.divider()

    collection_kpis(data)

    # ===============================
    # Charts
    # ===============================

    st.divider()

    left, right = st.columns(2)

    with left:
        
        with st.container(border=True):
            aging_section(data)

    with right:
        with st.container(border=True):
            locality_section(data)


    # ===============================
    # Tables
    # ===============================

    st.divider()

    left, right = st.columns(2)

    with left:
        with st.container(border=True):
            top_customers_section(data)

    with right:
        with st.container(border=True):
            high_risk_section(data)

    # ===============================
    # Download
    # ===============================

    st.divider()

    with st.container(border=True):

        st.markdown("### ⬇ Export")

        csv = filtered_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download CSV",
            csv,
            file_name="collections.csv",
            mime="text/csv",
            use_container_width=True,
        )

    # ===============================
    # Raw Data
    # ===============================

    with st.container(border=True):

        with st.expander("📄 View Filtered Data"):

            st.dataframe(
                filtered_df,
                use_container_width=True,
                hide_index=True,
            )