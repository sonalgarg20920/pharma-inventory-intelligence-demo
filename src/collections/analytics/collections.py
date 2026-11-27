import pandas as pd
from src.collections.analytics.collections_utils import (
    add_aging_percentages,
    add_customer_metrics,
)

def get_collection_summary(df: pd.DataFrame) -> dict:
    return {
        "total_outstanding": df["dueamt"].sum(),
        "unique_customers": (
            df[["account", "locality"]]
            .fillna("Unknown")
            .drop_duplicates()
            .shape[0]
        ),
        "customer_records": len(df),
        "total_pdc": df["pdcamt"].sum(),
        "total_net_receivable": df["netamt"].sum(),
    }

def get_aging_summary(df):
    return {
        "0_30": df["0_30"].sum(),
        "30_60": df["30_60"].sum(),
        "60_90": df["60_90"].sum(),
        "90_120": df["90_120"].sum(),
        "gt_120": df["gt_120"].sum(),
    }

def get_top_outstanding_customers(df, top_n=10):

    df = add_customer_metrics(df)

    top = (
        df.sort_values("dueamt", ascending=False)
          .head(top_n)
    )

    return top[
        [
            "account",
            "locality",
            "dueamt",
            "0_30_pct",
            "30_60_pct",
            "60_90_pct",
            "90_120_pct",
            "gt_120_pct"
        ]
    ]

def get_overdue_customers(
    df: pd.DataFrame,
    top_n: int = 10
) -> pd.DataFrame:

    overdue = (
        df[df["gt_120"] > 0]
        .sort_values("gt_120", ascending=False)
        .head(top_n)
        .copy()
    )

    overdue = add_aging_percentages(overdue)

    return overdue[
        [
            "account",
            "locality",
            "dueamt",
            "gt_120",
            "gt_120_pct"
        ]
    ]

def get_locality_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate collection summary grouped by locality.
    """

    locality_summary = (
        df.groupby("locality", dropna=False)
        .agg(
            customers=("account", "count"),
            outstanding=("dueamt", "sum"),
            avg_outstanding=("dueamt", "mean"),
            pdc=("pdcamt", "sum"),
            overdue_gt_120=("gt_120", "sum")
        )
        .reset_index()
    )

    locality_summary["gt_120_pct"] = (
        locality_summary["overdue_gt_120"]
        / locality_summary["outstanding"]
        * 100
    ).round(1)

    return locality_summary.sort_values(
        "outstanding",
        ascending=False
    )

def get_high_risk_customers(df, threshold=80, top_n=10):

    df = add_customer_metrics(df)

    high_risk = (
        df[df["overdue_60_plus_pct"] >= threshold]
        .sort_values("dueamt", ascending=False)
        .head(top_n)
        .copy()
    )

    return high_risk[
        [
            "account",
            "locality",
            "dueamt",
            "overdue_60_plus_pct",
            "gt_120_pct",
        ]
    ]