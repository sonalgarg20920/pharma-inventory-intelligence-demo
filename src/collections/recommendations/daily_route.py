import pandas as pd
from datetime import datetime

# ERP day name mapping
DAY_MAPPING = {
    "MONDAY": "MONDAY",
    "TUESDAY": "TUESDAY",
    "WEDNESDAY": "WEDNUSDAY",   # ERP spelling
    "THURSDAY": "THURSDAY",
    "FRIDAY": "FRIDAY",
    "SATURDAY": "SATURDAY"
}

def get_daily_route(df: pd.DataFrame, day: str = None) -> pd.DataFrame:
    """
    Returns today's collection route.

    Parameters
    ----------
    df : Payment dataframe

    day : Optional
        MONDAY, TUESDAY...
        If None, today's weekday is used.
    """

    if day is None:
        day = datetime.today().strftime("%A").upper()

    if day == "SUNDAY":
        return pd.DataFrame()

    search_day = DAY_MAPPING.get(day)

    if search_day is None:
        raise ValueError(f"Invalid day: {day}")

    result = df[
        df["locality"]
        .fillna("")
        .str.upper()
        .str.contains(search_day, regex=False)
    ].copy()

    return result.sort_values(
        "dueamt",
        ascending=False
    )

def get_daily_route(df: pd.DataFrame, day: str = None) -> pd.DataFrame:
    """
    Returns today's collection route.

    Parameters
    ----------
    df : Payment dataframe

    day : Optional
        MONDAY, TUESDAY...
        If None, today's weekday is used.
    """

    if day is None:
        day = datetime.today().strftime("%A").upper()

    if day == "SUNDAY":
        return pd.DataFrame()

    search_day = DAY_MAPPING.get(day)

    if search_day is None:
        raise ValueError(f"Invalid day: {day}")

    result = df[
        df["locality"]
        .fillna("")
        .str.upper()
        .str.contains(search_day, regex=False)
    ].copy()

    return result.sort_values(
        "dueamt",
        ascending=False
    )

def get_daily_route_summary(route_df: pd.DataFrame) -> dict:

    if route_df.empty:
        return {}

    return {
        "customers": route_df["account"].nunique(),
        "outstanding": route_df["dueamt"].sum(),
        "pdc": route_df["pdcamt"].sum(),
        "overdue_gt_120": route_df["gt_120"].sum()
    }

def print_daily_route_summary(summary: dict):

    print("\n===== TODAY'S COLLECTION ROUTE =====")

    print(f"Customers      : {summary['customers']}")
    print(f"Outstanding    : ₹{summary['outstanding']:,.2f}")
    print(f"PDC            : ₹{summary['pdc']:,.2f}")
    print(f">120 Days      : ₹{summary['overdue_gt_120']:,.2f}")

    overdue_pct = (
        summary["overdue_gt_120"] /
        summary["outstanding"] * 100
    )

    print(f">120 %         : {overdue_pct:.1f}%")