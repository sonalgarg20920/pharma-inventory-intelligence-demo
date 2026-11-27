import pandas as pd


def calculate_locality_priority(locality_summary: pd.DataFrame) -> pd.DataFrame:
    """
    Assign a priority score (0-100) to each locality.
    """

    df = locality_summary.copy()

    # Normalize to 0-100
    df["outstanding_score"] = (
        df["outstanding"] / df["outstanding"].max()
    ) * 100

    df["overdue_score"] = (
        df["gt_120_pct"] / df["gt_120_pct"].max()
    ) * 100

    df["avg_score"] = (
        df["avg_outstanding"] / df["avg_outstanding"].max()
    ) * 100

    df["priority_score"] = (
        0.5 * df["outstanding_score"]
        + 0.3 * df["overdue_score"]
        + 0.2 * df["avg_score"]
    ).round(1)

    return df.sort_values(
        "priority_score",
        ascending=False
    )