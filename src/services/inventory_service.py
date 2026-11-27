import pandas as pd


def prepare_inventory_data(df: pd.DataFrame) -> pd.DataFrame:

    df = df.copy()

    # =========================================
    # Clean column names
    # =========================================

    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("(", "", regex=False)
        .str.replace(")", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.replace("/", "_", regex=False)
        .str.replace("'", "", regex=False)
    )

    # =========================================
    # Clean product name
    # =========================================
    if "stock" not in df.columns and "stock_qty" in df.columns:
        df["stock"] = df["stock_qty"]
    if "marketing_group" not in df.columns:
        groups = [
            "Demo Group A",
            "Demo Group B",
            "Demo Group C",
            "Demo Group D",
        ]

        df["marketing_group"] = [
            groups[i % len(groups)]
            for i in range(len(df))
        ]
    if "category" not in df.columns:
        categories = [
            "Tablets",
            "Capsules",
            "Syrups",
            "Injectables",
            "Other",
        ]
        df["category"] = [
            categories[i % len(categories)] for i in range(len(df))
        ]
    if "product" in df.columns:

        df["product"] = (
            df["product"]
            .astype(str)
            .str.strip()
        )

        df["product_key"] = (
            df["product"]
            .astype(str)
            .str.upper()
            .str.strip()
            .str.replace(
                r"\s+",
                " ",
                regex=True
            )
        )

    # =========================================
    # Convert expiry date
    # =========================================

    df["expirydate"] = pd.to_datetime(
        df["expirydate"],
        errors="coerce"
    )

    # =========================================
    # Days to expiry
    # =========================================

    today = pd.Timestamp.today().normalize()

    df["days_to_expiry"] = (
        df["expirydate"] - today
    ).dt.days

    # =========================================
    # Remove invalid records
    # =========================================

    df = df[
        (df["stock_value"] > 0)
        &
        (df["days_to_expiry"] >= 0)
    ].copy()

    # =========================================
    # Expiry bucket
    # =========================================

    df["expiry_bucket"] = df[
        "days_to_expiry"
    ].apply(get_expiry_bucket)

    return df


def get_expiry_bucket(days):

    if days < 30:
        return "<30 Days"

    elif days < 60:
        return "30-60 Days"

    elif days < 90:
        return "60-90 Days"

    elif days < 120:
        return "90-120 Days"

    elif days < 150:
        return "120-150 Days"

    else:
        return "150+ Days"


def get_inventory_summary(df: pd.DataFrame) -> dict:

    total_inventory = df["stock_value"].sum()

    risk_inventory = df[
        df["expiry_bucket"].isin(
            ["<30 Days", "30-60 Days"]
        )
    ]["stock_value"].sum()

    risk_percentage = (
        risk_inventory / total_inventory * 100
        if total_inventory > 0
        else 0
    )

    return {
        "total_inventory": total_inventory,
        "risk_inventory": risk_inventory,
        "risk_percentage": risk_percentage,
    }

def get_expiry_bucket(days):

    if days < 30:
        return "<30 Days"

    elif days < 60:
        return "30-60 Days"

    elif days < 90:
        return "60-90 Days"

    elif days < 120:
        return "90-120 Days"

    elif days < 150:
        return "120-150 Days"

    else:
        return "150+ Days"


def get_inventory_summary(df: pd.DataFrame) -> dict:

    total_inventory = df["stock_value"].sum()

    risk_inventory = df[
        df["expiry_bucket"].isin(
            ["<30 Days", "30-60 Days"]
        )
    ]["stock_value"].sum()

    risk_percentage = (
        risk_inventory / total_inventory * 100
        if total_inventory > 0
        else 0
    )

    return {
        "total_inventory": total_inventory,
        "risk_inventory": risk_inventory,
        "risk_percentage": risk_percentage,
    }