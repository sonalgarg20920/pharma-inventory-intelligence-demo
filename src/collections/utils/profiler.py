import pandas as pd


def profile_payment_data(df: pd.DataFrame) -> None:
    print("=" * 50)
    print("PAYMENT REPORT PROFILE")
    print("=" * 50)

    print(f"\nRows: {len(df)}")
    print(f"Columns: {len(df.columns)}")

    print("\nColumn Names:")
    print(list(df.columns))

    print("\nData Types:")
    print(df.dtypes)

    print("\nMissing Values:")
    print(df.isnull().sum())

