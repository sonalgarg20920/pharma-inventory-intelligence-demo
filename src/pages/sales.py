import streamlit as st
import pandas as pd

from src.services.sales_data_service import load_sales_data


# --------------------------------------------------
# FORMATTING
# --------------------------------------------------

def format_inr(value):
    """
    Format INR values into readable Cr / L / K format.
    """

    value = float(value)

    if abs(value) >= 1_00_00_000:
        return f"₹{value / 1_00_00_000:.2f} Cr"

    if abs(value) >= 1_00_000:
        return f"₹{value / 1_00_000:.2f} L"

    if abs(value) >= 1_000:
        return f"₹{value / 1_000:.1f} K"

    return f"₹{value:,.0f}"


# --------------------------------------------------
# CALCULATE SALES METRICS
# --------------------------------------------------

def calculate_sales_metrics(df):

    df = df.copy()

    # --------------------------------------------------
    # STANDARDIZE COLUMN NAMES
    # --------------------------------------------------

    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("(", "", regex=False)
        .str.replace(")", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.replace("/", "_", regex=False)
        .str.replace("'", "", regex=False)
    )

    # --------------------------------------------------
    # HANDLE COLUMN ALIASES
    # --------------------------------------------------

    if "amount" not in df.columns:
        if "sales_amount" in df.columns:
            df["amount"] = df["sales_amount"]
        else:
            raise ValueError(
                f"Sales amount column not found. Available columns: {list(df.columns)}"
            )

    if "cost_rate" not in df.columns:
        if "purchase_rate" in df.columns:
            df["cost_rate"] = df["purchase_rate"]
        else:
            df["cost_rate"] = 0

    if "qtyunit1" not in df.columns:
        raise ValueError(
            f"Quantity column not found. Available columns: {list(df.columns)}"
        )

    # --------------------------------------------------
    # NUMERIC CONVERSION
    # --------------------------------------------------

    for column in [
        "amount",
        "cost_rate",
        "qtyunit1",
    ]:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        ).fillna(0)

    # --------------------------------------------------
    # ERP GROSS MARGIN FORMULA
    # Margin = Sales Amount - (Cost Rate × Quantity)
    # --------------------------------------------------

    df["gross_margin"] = (
        df["amount"]
        - (df["cost_rate"] * df["qtyunit1"])
    )

    # --------------------------------------------------
    # MONTH
    # --------------------------------------------------

    if "entry_date" in df.columns:
        df["entry_date"] = pd.to_datetime(
            df["entry_date"],
            errors="coerce"
        )

        df["month"] = (
            df["entry_date"]
            .dt.to_period("M")
            .astype(str)
        )
    else:
        raise ValueError(
            f"Entry date column not found. Available columns: {list(df.columns)}"
        )

    return df
# --------------------------------------------------
# SALES PAGE
# --------------------------------------------------

def show():

    st.title("📈 Sales Intelligence")

    # --------------------------------------------------
    # LOAD DATA
    # --------------------------------------------------

    with st.spinner("Loading sales data..."):

        sales_data = load_sales_data()

        sales_df = sales_data["data"]

    if sales_df.empty:

        st.warning("No sales data available.")

        return

    # Calculate metrics

    sales_df = calculate_sales_metrics(
        sales_df
    )

    # --------------------------------------------------
    # YTD PERFORMANCE
    # --------------------------------------------------

    st.subheader("📌 YTD Performance")

    # Latest year in the available data

    current_year = sales_df[
        "entry_date"
    ].dt.year.max()

    # Financial year starts in April

    ytd_df = sales_df[
        (
            sales_df["entry_date"].dt.year
            == current_year
        )
        &
        (
            sales_df["entry_date"].dt.month
            >= 4
        )
    ].copy()

    ytd_units = ytd_df[
        "qtyunit1"
    ].sum()

    ytd_sales = ytd_df[
        "amount"
    ].sum()

    ytd_margin = ytd_df[
        "gross_margin"
    ].sum()

    ytd_margin_pct = (
        ytd_margin / ytd_sales * 100
        if ytd_sales != 0
        else 0
    )

    # Determine latest available month

    latest_month = sales_df[
        sales_df["entry_date"].dt.year
        == current_year
    ]["entry_date"].max()

    latest_month_name = latest_month.strftime(
        "%b %Y"
    )

    st.caption(
        f"Financial Year {current_year}-{str(current_year + 1)[-2:]} "
        f"• Apr {current_year} – {latest_month_name}"
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Units Sold",
            f"{ytd_units:,.0f}"
        )

    with col2:

        st.metric(
            "Sales",
            format_inr(ytd_sales)
        )

    with col3:

        st.metric(
            "Gross Margin",
            format_inr(ytd_margin)
        )

    with col4:

        st.metric(
            "Margin %",
            f"{ytd_margin_pct:.2f}%"
        )

    # --------------------------------------------------
    # MONTHLY SALES PERFORMANCE
    # --------------------------------------------------

    st.subheader("📅 Monthly Sales Performance")

    monthly = (
        sales_df
        .groupby(
            "month",
            as_index=False
        )
        .agg(
            units_sold=(
                "qtyunit1",
                "sum"
            ),
            sales=(
                "amount",
                "sum"
            ),
            gross_margin=(
                "gross_margin",
                "sum"
            ),
        )
        .sort_values("month")
    )

    # Margin %

    monthly["margin_pct"] = 0.0

    valid_sales = (
        monthly["sales"] != 0
    )

    monthly.loc[
        valid_sales,
        "margin_pct"
    ] = (
        monthly.loc[
            valid_sales,
            "gross_margin"
        ]
        /
        monthly.loc[
            valid_sales,
            "sales"
        ]
        * 100
    )

    # --------------------------------------------------
    # DISPLAY MONTHLY TABLE
    # --------------------------------------------------

    monthly_display = monthly.copy()

    monthly_display["Month"] = (
        pd.to_datetime(
            monthly_display["month"]
        )
        .dt.strftime("%b-%Y")
    )

    monthly_display["Units Sold"] = (
        monthly_display[
            "units_sold"
        ]
        .round(0)
        .astype(int)
    )

    monthly_display["Sales"] = (
        monthly_display[
            "sales"
        ]
        .apply(format_inr)
    )

    monthly_display["Gross Margin"] = (
        monthly_display[
            "gross_margin"
        ]
        .apply(format_inr)
    )

    monthly_display["Margin %"] = (
        monthly_display[
            "margin_pct"
        ]
        .round(2)
        .astype(str)
        + "%"
    )

    monthly_display = monthly_display[
        [
            "Month",
            "Units Sold",
            "Sales",
            "Gross Margin",
            "Margin %",
        ]
    ]

    st.dataframe(
        monthly_display,
        use_container_width=True,
        hide_index=True,
    )

    # --------------------------------------------------
    # MONTHLY SALES TREND
    # --------------------------------------------------

    st.subheader("📊 Monthly Sales & Margin Trend")

    chart_data = monthly.copy()

    chart_data["Month"] = pd.to_datetime(
        chart_data["month"]
    )

    chart_data = chart_data.set_index(
        "Month"
    )

    st.line_chart(
        chart_data[
            [
                "sales",
                "gross_margin",
            ]
        ]
    )

    # --------------------------------------------------
    # PRODUCT PERFORMANCE
    # --------------------------------------------------

    st.subheader("💊 Product Performance")

    product_monthly = (
        sales_df
        .groupby(
            [
                "month",
                "product_key",
                "product",
            ],
            as_index=False
        )
        .agg(
            units_sold=(
                "qtyunit1",
                "sum"
            ),
            sales=(
                "amount",
                "sum"
            ),
            gross_margin=(
                "gross_margin",
                "sum"
            ),
        )
    )

    product_monthly["margin_pct"] = 0.0

    valid_sales = (
        product_monthly["sales"] != 0
    )

    product_monthly.loc[
        valid_sales,
        "margin_pct"
    ] = (
        product_monthly.loc[
            valid_sales,
            "gross_margin"
        ]
        /
        product_monthly.loc[
            valid_sales,
            "sales"
        ]
        * 100
    )

    # --------------------------------------------------
    # PRODUCT FILTERS
    # --------------------------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:

        month_options = sorted(
            product_monthly[
                "month"
            ].unique(),
            reverse=True
        )

        selected_month = st.selectbox(
            "📅 Month",
            options=[
                "All"
            ] + month_options,
            format_func=lambda x: (
                "All Months"
                if x == "All"
                else pd.to_datetime(
                    x
                ).strftime("%b-%Y")
            ),
        )

    with col2:

        product_search = st.text_input(
            "🔎 Product",
            placeholder="Search product..."
        )

    with col3:

        sort_by = st.selectbox(
            "↕ Sort By",
            [
                "Sales",
                "Gross Margin",
                "Units Sold",
                "Margin %",
            ]
        )

    # --------------------------------------------------
    # APPLY FILTERS
    # --------------------------------------------------

    filtered = product_monthly.copy()

    if selected_month != "All":

        filtered = filtered[
            filtered["month"]
            == selected_month
        ]

    if product_search:

        filtered = filtered[
            filtered["product"]
            .str.contains(
                product_search,
                case=False,
                na=False
            )
        ]

    # --------------------------------------------------
    # PRODUCT AGGREGATION
    # --------------------------------------------------

    if selected_month == "All":

        product_summary = (
            filtered
            .groupby(
                [
                    "product_key",
                    "product",
                ],
                as_index=False
            )
            .agg(
                units_sold=(
                    "units_sold",
                    "sum"
                ),
                sales=(
                    "sales",
                    "sum"
                ),
                gross_margin=(
                    "gross_margin",
                    "sum"
                ),
            )
        )

    else:

        product_summary = filtered[
            [
                "product_key",
                "product",
                "units_sold",
                "sales",
                "gross_margin",
            ]
        ].copy()

    # --------------------------------------------------
    # PRODUCT MARGIN %
    # --------------------------------------------------

    product_summary["margin_pct"] = 0.0

    valid_sales = (
        product_summary["sales"] != 0
    )

    product_summary.loc[
        valid_sales,
        "margin_pct"
    ] = (
        product_summary.loc[
            valid_sales,
            "gross_margin"
        ]
        /
        product_summary.loc[
            valid_sales,
            "sales"
        ]
        * 100
    )

    # --------------------------------------------------
    # SORT
    # --------------------------------------------------

    sort_mapping = {

        "Sales": "sales",

        "Gross Margin": "gross_margin",

        "Units Sold": "units_sold",

        "Margin %": "margin_pct",
    }

    product_summary = (
        product_summary
        .sort_values(
            sort_mapping[sort_by],
            ascending=False
        )
    )

    # --------------------------------------------------
    # DISPLAY PRODUCT TABLE
    # --------------------------------------------------

    product_display = (
        product_summary.copy()
    )

    product_display["Units Sold"] = (
        product_display[
            "units_sold"
        ]
        .round(0)
        .astype(int)
    )

    product_display["Sales"] = (
        product_display[
            "sales"
        ]
        .apply(format_inr)
    )

    product_display["Gross Margin"] = (
        product_display[
            "gross_margin"
        ]
        .apply(format_inr)
    )

    product_display["Margin %"] = (
        product_display[
            "margin_pct"
        ]
        .round(2)
        .astype(str)
        + "%"
    )

    product_display = product_display[
        [
            "product",
            "Units Sold",
            "Sales",
            "Gross Margin",
            "Margin %",
        ]
    ]

    product_display = (
        product_display
        .rename(
            columns={
                "product": "Product"
            }
        )
    )

    st.dataframe(
        product_display,
        use_container_width=True,
        hide_index=True,
    )

    # --------------------------------------------------
    # DOWNLOAD
    # --------------------------------------------------

    csv = product_display.to_csv(
        index=False
    )

    st.download_button(
        "⬇ Download Product Sales CSV",
        data=csv,
        file_name=(
            "product_sales_analysis.csv"
        ),
        mime="text/csv",
    )