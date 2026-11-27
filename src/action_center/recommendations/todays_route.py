import pandas as pd

from src.collections.analytics.collections_utils import (
    add_customer_metrics,
)


def get_todays_route(
    df: pd.DataFrame,
    min_outstanding: float = 25000,
    overdue_threshold: float = 80,
    top_n: int = 10,
) -> pd.DataFrame:
    """
    Recommend customers to visit today.

    Criteria:
    - Outstanding >= min_outstanding
    - 60+ Days % >= overdue_threshold
    """

    df = add_customer_metrics(df)

    route = (
        df[
            (df["dueamt"] >= min_outstanding)
            &
            (df["overdue_60_plus_pct"] >= overdue_threshold)
        ]
        .sort_values(
            "dueamt",
            ascending=False,
        )
        .head(top_n)
        .copy()
    )

    return route[
        [
            "account",
            "locality",
            "dueamt",
            "overdue_60_plus_pct",
            "gt_120_pct",
        ]
    ]