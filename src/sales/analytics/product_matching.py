import pandas as pd
from rapidfuzz import process, fuzz


def find_product_matches(
    sales_df: pd.DataFrame,
    inventory_df: pd.DataFrame,
    top_n: int = 3,
    score_cutoff: int = 60,
) -> pd.DataFrame:

    # -----------------------------------------
    # Product lists
    # -----------------------------------------

    sales_products = (
        sales_df["product"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    inventory_products = (
        inventory_df["nametodisplay"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    inventory_keys = set(
        inventory_df["product_key"]
        .dropna()
        .astype(str)
    )

    # -----------------------------------------
    # Identify unmatched products
    # -----------------------------------------

    unmatched_sales = [
        product
        for product in sales_products
        if product.upper().strip()
        not in inventory_keys
    ]

    # -----------------------------------------
    # Sales metrics for unmatched products
    # -----------------------------------------

    sales_metrics = (
        sales_df[
            sales_df["product"].isin(unmatched_sales)
        ]
        .groupby("product")
        .agg(
            transaction_count=("product", "size"),
            sales_value=("amount", "sum"),
        )
        .reset_index()
    )

    # -----------------------------------------
    # Find fuzzy candidates
    # -----------------------------------------

    results = []

    for sales_product in unmatched_sales:

        matches = process.extract(
            sales_product,
            inventory_products,
            scorer=fuzz.token_set_ratio,
            limit=top_n,
            score_cutoff=score_cutoff,
        )

        metrics = sales_metrics[
            sales_metrics["product"]
            == sales_product
        ]

        if metrics.empty:
            continue

        transaction_count = metrics.iloc[0][
            "transaction_count"
        ]

        sales_value = metrics.iloc[0][
            "sales_value"
        ]

        for inventory_product, score, _ in matches:

            results.append({
                "sales_product": sales_product,
                "transaction_count": transaction_count,
                "sales_value": sales_value,
                "possible_inventory_product":
                    inventory_product,
                "similarity_score": score,
            })

    result_df = pd.DataFrame(results)

    # -----------------------------------------
    # Sort by sales value
    # -----------------------------------------

    result_df = result_df.sort_values(
        [
            "sales_value",
            "similarity_score"
        ],
        ascending=[
            False,
            False
        ]
    )

    return result_df