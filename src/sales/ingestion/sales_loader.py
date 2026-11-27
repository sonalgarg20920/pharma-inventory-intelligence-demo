import csv
from pathlib import Path
import pandas as pd

SALES_FOLDER = Path("data/sales")
def load_sales_csv(file_path):

    file_path = Path(file_path)

    # --------------------------------------------------
    # FIND THE HEADER ROW WITHOUT PARSING THE WHOLE FILE
    # --------------------------------------------------

    header_row = None

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.reader(file)

        for index, row in enumerate(reader):

            values = [
                str(value).strip().lower()
                for value in row
            ]

            if (
                "entry date" in values
                and "amount" in values
                and "product" in values
            ):
                header_row = index
                break

    if header_row is None:
        raise ValueError(
            "Could not locate the sales report header."
        )

    # --------------------------------------------------
    # READ DATA FROM THE DETECTED HEADER ROW
    # --------------------------------------------------

    df = pd.read_csv(
        file_path,
        skiprows=header_row,
        engine="python",
        encoding="utf-8-sig"
    )

    return df
# =========================================
# CLEAN ONE SALES DATAFRAME
# =========================================

def clean_sales_data(df):

    df = df.copy()

    # -------------------------------------
    # Clean column names
    # -------------------------------------

    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("(", "", regex=False)
        .str.replace(")", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.replace("/", "_", regex=False)
        .str.replace("'", "", regex=False)
    )

    # -------------------------------------
    # Convert date
    # -------------------------------------

    if "entry_date" in df.columns:

        # Remove leading/trailing spaces
        df["entry_date"] = (
            df["entry_date"]
            .astype(str)
            .str.strip()
        )

        # Convert DD/MM/YYYY
        df["entry_date"] = pd.to_datetime(
            df["entry_date"],
            format="%d/%m/%Y",
            errors="coerce"
        )

        # Remove rows without a valid date
        df = df[
            df["entry_date"].notna()
        ].copy()

    # -------------------------------------
    # Convert numeric columns
    # -------------------------------------

    numeric_columns = [
        "qtyunit1",
        "free_qtyunit1",
        "amount",
        "margin",
    ]

    for column in numeric_columns:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            ).fillna(0)

    # -------------------------------------
    # Clean product name
    # -------------------------------------

    if "product" in df.columns:

        df["product"] = (
            df["product"]
            .astype(str)
            .str.strip()
        )

        # Remove invalid product names
        df = df[
            ~df["product"].str.lower().isin(
                ["0", "0.0", "", "nan", "none"]
            )
        ].copy()

        # Normalized key for matching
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

    return df


# =========================================
# LOAD ALL SALES CSVs
# =========================================

def load_all_sales():

    files = sorted(
        SALES_FOLDER.glob("*.csv")
    )

    if not files:

        raise FileNotFoundError(
            "No sales CSV files found in data/sales/"
        )

    all_sales = []

    for file_path in files:

        print(
            f"Loading sales file: {file_path.name}"
        )

        df = load_sales_csv(
            file_path
        )

        df = clean_sales_data(
            df
        )

        all_sales.append(df)

    # -------------------------------------
    # Combine all files
    # -------------------------------------

    sales_df = pd.concat(
        all_sales,
        ignore_index=True
    )

    return sales_df