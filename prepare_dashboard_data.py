"""Create dashboard CSV exports using the cleaning steps already in this project."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent


def read(name):
    path = ROOT / name
    if not path.exists():
        raise FileNotFoundError(f"Required source file not found: {path}")
    return pd.read_csv(path, low_memory=False)


def clean_area(df):
    if "area" in df:
        df["area"] = (df["area"].astype("string").str.strip().str.lower()
                      .str.replace(r"\s+", " ", regex=True).str.title())
        df["area"] = df["area"].replace({
            "Gulistan E Johar": "Gulistan-E-Johar",
            "Gulshan E Iqbal": "Gulshan-E-Iqbal",
        })
    return df


def clean_dates(df, columns):
    for col in columns:
        if col in df:
            parsed = pd.to_datetime(df[col], format="mixed", errors="coerce", dayfirst=True)
            df[col] = parsed.dt.strftime("%Y-%m-%d")
    return df


def main():
    bookings = read("bookings_messy.csv").drop_duplicates().copy()
    customers = read("customers_messy.csv").drop_duplicates().copy()
    payments = read("payments_messy.csv").drop_duplicates().copy()

    bookings = clean_area(bookings)
    customers = clean_area(customers)
    bookings = clean_dates(bookings, ["booked_at", "scheduled_for"])
    customers = clean_dates(customers, ["signup_date"])

    if "quoted_price_pkr" in bookings:
        bookings["quoted_price_pkr"] = pd.to_numeric(bookings["quoted_price_pkr"], errors="coerce")
        bookings.loc[bookings["quoted_price_pkr"] < 0, "quoted_price_pkr"] = np.nan
        median = bookings["quoted_price_pkr"].median()
        if pd.notna(median):
            bookings["quoted_price_pkr"] = bookings["quoted_price_pkr"].fillna(median)

    if "email" in customers:
        mode = customers["email"].mode(dropna=True)
        if not mode.empty:
            customers["email"] = customers["email"].fillna(mode.iloc[0])

    if "amount_pkr" in payments:
        payments["amount_pkr"] = (payments["amount_pkr"].astype("string")
                                  .str.replace(",", "", regex=False)
                                  .str.replace(r"(?i)\bPKR\b|\bRS\.?\b", "", regex=True)
                                  .str.strip())
        payments["amount_pkr"] = pd.to_numeric(payments["amount_pkr"], errors="coerce")
    if "paid_at" in payments:
        payments["paid_at"] = pd.to_datetime(payments["paid_at"], errors="coerce", dayfirst=True).dt.strftime("%Y-%m-%d")

    outputs = {
        "bookings_cleaned.csv": bookings,
        "customers_cleaned.csv": customers,
        "payments_cleaned.csv": payments,
    }
    for filename, frame in outputs.items():
        frame.to_csv(ROOT / filename, index=False)
        print(f"{filename}: {len(frame):,} rows, {len(frame.columns)} columns")


if __name__ == "__main__":
    main()
