from pathlib import Path
from src.action_center.recommendations.todays_route import (
    get_todays_route,
)

from src.collections.ingestion.payment_loader import load_payment_report

from src.collections.analytics.collections import (
    get_collection_summary,
    get_aging_summary,
    get_locality_summary,
    get_top_outstanding_customers,
    get_high_risk_customers,
)

PAYMENT_FILE = Path("data/sample/synthetic_payment_report_demo.xlsx")


def load_collection_data():

    df = load_payment_report(PAYMENT_FILE)

    return {
        "summary": get_collection_summary(df),
        "aging": get_aging_summary(df),
        "locality": get_locality_summary(df),
        "top_customers": get_top_outstanding_customers(df),
        "high_risk": get_high_risk_customers(df),
        "data": df,
    }

def build_collection_dashboard(df):

    return {

        "summary": get_collection_summary(df),

        "aging": get_aging_summary(df),

        "locality": get_locality_summary(df),

        "top_customers": get_top_outstanding_customers(df),

        "high_risk": get_high_risk_customers(df),

        "data": df

    }

def load_action_center_data(df):

    return {
        "todays_route": get_todays_route(df)
    }