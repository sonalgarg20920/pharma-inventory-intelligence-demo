import pandas as pd


AGING_BUCKETS = [
    "0_30",
    "30_60",
    "60_90",
    "90_120",
    "gt_120"
]


def add_aging_percentages(df: pd.DataFrame) -> pd.DataFrame:
    """
    Adds percentage contribution of each aging bucket
    with respect to the customer's total outstanding.
    """

    result = df.copy()

    for bucket in AGING_BUCKETS:
        result[f"{bucket}_pct"] = (
            result[bucket]
            .div(result["dueamt"])
            .mul(100)
            .round(1)
        )

    return result

def format_aging_profile(df: pd.DataFrame) -> pd.DataFrame:

    result = add_aging_percentages(df)

    buckets = ["0_30", "30_60", "60_90", "90_120", "gt_120"]

    for bucket in buckets:
        result[f"{bucket}_profile"] = (
            "₹"
            + result[bucket].round(0).astype(int).astype(str)
            + " ("
            + result[f"{bucket}_pct"].astype(str)
            + "%)"
        )

    return result

def add_customer_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Enrich customer records with derived metrics.
    """

    result = add_aging_percentages(df)

    result["overdue_90_plus_pct"] = (
        (
            result["90_120"] +
            result["gt_120"]
        ) / result["dueamt"] * 100
    ).round(1)

    result["overdue_60_plus_pct"] = (
        (
            result["60_90"] +
            result["90_120"] +
            result["gt_120"]
        ) / result["dueamt"] * 100
    ).round(1)

    return result