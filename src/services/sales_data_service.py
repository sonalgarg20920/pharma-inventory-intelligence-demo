from src.sales.ingestion.sales_loader import (
    load_all_sales,
)


def load_sales_data():

    df = load_all_sales()

    return {
        "data": df
    }