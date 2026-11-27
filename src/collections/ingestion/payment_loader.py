from pathlib import Path
import pandas as pd
import re

from typing import Union

def load_payment_report(file_path: Union[str, Path]) -> pd.DataFrame:

    file_path = Path(file_path)

    raw_df = pd.read_excel(file_path, header=None)

    header_row = detect_header_row(raw_df)

    df = pd.read_excel(file_path, header=header_row)

    df = clean_column_names(df)
    df = df[df["dueamt"] > 0].copy()
    df = df[df["account"].str.strip().str.upper() != "GRAND TOTAL"]
    df.reset_index(drop=True, inplace=True)
    df["locality"] = (
        df["locality"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .replace({
              "": "Unknown",
              "BLANK": "Unknown",
              "Not Define": "Unknown",
              "NOT DEFINE": "Unknown",
              "nan": "Unknown"
        })
    )
    return df


def detect_header_row(df: pd.DataFrame) -> int:
    """
    Detect the header row by looking for the 'Account' column.
    """

    for index, row in df.iterrows():

        values = row.astype(str).str.strip()

        if "Account" in values.values:
            return index

    raise ValueError("Could not detect header row.")

def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize column names.
    """

    cleaned_columns = []

    for col in df.columns:

        col = str(col).strip().lower()

        col = col.replace(">", "gt_")
        col = col.replace("<", "lt_")

        col = col.replace("-", "_")

        col = col.replace(" ", "_")

        col = re.sub(r"_+", "_", col)

        cleaned_columns.append(col)

    df.columns = cleaned_columns

    return df