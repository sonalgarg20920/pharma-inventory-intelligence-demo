import pandas as pd


def calculate_margin(sales_df: pd.DataFrame) -> pd.DataFrame:

    df = sales_df.copy()

    # ---------------------------------------------------------
    # Ensure numeric columns
    # ---------------------------------------------------------

    numeric_columns = [
        "amount",
        "cost_rate",
        "qtyunit1",
    ]

    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            ).fillna(0)

    # ---------------------------------------------------------
    # Calculate gross margin
    #
    # ERP formula:
    # Margin = Sales Amount - (Cost Rate × Quantity)
    # ---------------------------------------------------------

    df["calculated_margin"] = (
        df["amount"]
        - (
            df["cost_rate"]
            * df["qtyunit1"]
        )
    )

    # ---------------------------------------------------------
    # Product-level margin
    # ---------------------------------------------------------

    product_margin = (
        df.groupby(
            ["product_key", "product"],
            as_index=False
        )
        .agg(
            sales_value=("amount", "sum"),
            quantity_sold=("qtyunit1", "sum"),
            gross_margin=("calculated_margin", "sum"),
        )
    )

    # ---------------------------------------------------------
    # Margin %
    # ---------------------------------------------------------

    product_margin["margin_pct"] = 0.0

    valid_sales = (
        product_margin["sales_value"] != 0
    )

    product_margin.loc[valid_sales, "margin_pct"] = (
        product_margin.loc[valid_sales, "gross_margin"]
        / product_margin.loc[valid_sales, "sales_value"]
        * 100
    )

    return product_margin