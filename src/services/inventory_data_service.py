import pandas as pd
from pathlib import Path

from src.services.inventory_service import (
    prepare_inventory_data,
    get_inventory_summary,
)

INVENTORY_FILE = Path("data/sample/synthetic_inventory_demo.xlsx")


def load_inventory_data():

    # Load local synthetic inventory data (no Gmail dependency)
    df = pd.read_excel(INVENTORY_FILE)

    # Process using existing inventory analytics
    df = prepare_inventory_data(df)

    return {
        "summary": get_inventory_summary(df),
        "data": df,
        "email_info": {
            "source": "Synthetic demo dataset",
            "filename": INVENTORY_FILE.name,
            "file_path": str(INVENTORY_FILE),
        },
    }