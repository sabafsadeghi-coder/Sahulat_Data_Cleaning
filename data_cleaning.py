"""Reusable, deterministic cleaning pipeline for Sahulat's source datasets.

Run ``python data_cleaning.py`` to refresh the cleaned CSV exports and print a
before/after report. Source files are read only; only the *_cleaned.csv files
are written.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import pandas as pd


ROOT = Path(__file__).resolve().parent


@dataclass
class CleaningResult:
    frame: pd.DataFrame
    input_rows: int
    duplicates_removed: int
    missing_before: int
    missing_after: int
    actions: list[str]


def _read_source(name: str) -> pd.DataFrame:
    path = ROOT / f"{name}_messy.csv"
    if not path.is_file():
        raise FileNotFoundError(f"Required source dataset not found: {path}")
    return pd.read_csv(path, low_memory=False)


def _clean_area(frame: pd.DataFrame) -> None:
    if "area" not in frame:
        return
    frame["area"] = (frame["area"].astype("string").str.strip().str.lower()
                     .str.replace(r"\s+", " ", regex=True).str.title())
    frame["area"] = frame["area"].replace({
        "Gulistan E Johar": "Gulistan-E-Johar",
        "Gulshan E Iqbal": "Gulshan-E-Iqbal",
    })


def _clean_dates(frame: pd.DataFrame, columns: tuple[str, ...]) -> None:
    for column in columns:
        if column in frame:
            # Source timestamps are ISO-formatted. dayfirst=False preserves the
            # calendar date and avoids silently swapping month and day.
            source = frame[column].astype("string")
            has_time = source.str.contains(r"(?:T|\s)\d{1,2}:\d{2}", regex=True, na=False)
            parsed = pd.to_datetime(source, format="mixed", errors="coerce", dayfirst=False)
            date_only = parsed.dt.strftime("%Y-%m-%d")
            timestamp = parsed.dt.strftime("%Y-%m-%d %H:%M:%S")
            frame[column] = timestamp.where(has_time, date_only)


def _clean_bookings(frame: pd.DataFrame, actions: list[str]) -> None:
    _clean_area(frame)
    _clean_dates(frame, ("booked_at", "scheduled_for"))
    if "status" in frame:
        status = frame["status"].astype("string").str.strip()
        canonical_statuses = {
            "completed": "Completed",
            "pending": "Pending",
            "in progress": "In Progress",
            "cancelled": "Cancelled",
            "no-show": "No-show",
        }
        normalized_status = status.str.casefold().map(canonical_statuses).fillna(status)
        changed = int(status.ne(normalized_status).fillna(False).sum())
        frame["status"] = normalized_status
        actions.append(f"Standardized status labels across {changed:,} row(s)." if changed else "Checked booking status labels.")
    column = "quoted_price_pkr"
    if column not in frame:
        return
    prices = pd.to_numeric(frame[column].astype("string").str.replace(",", "", regex=False), errors="coerce")
    invalid = prices.isna() | prices.lt(0)
    invalid_count = int(invalid.sum())
    prices = prices.mask(prices.lt(0))
    median = prices.median()
    if pd.isna(median) and invalid_count:
        raise ValueError("Cannot impute quoted_price_pkr: the dataset has no valid non-negative price.")
    frame[column] = prices.fillna(median) if pd.notna(median) else prices
    actions.append(f"Validated prices and median-imputed {invalid_count:,} missing or invalid value(s)." if invalid_count else "Validated non-negative booking prices.")


def _clean_customers(frame: pd.DataFrame, actions: list[str]) -> None:
    _clean_area(frame)
    _clean_dates(frame, ("signup_date",))
    if "email" in frame:
        missing = int(frame["email"].isna().sum())
        # Do not assign a real customer's email to another record.
        frame["email"] = frame["email"].fillna("Not provided")
        actions.append(f"Marked {missing:,} missing email(s) as 'Not provided'." if missing else "Checked customer email completeness.")


def _clean_payments(frame: pd.DataFrame, actions: list[str]) -> None:
    if "amount_pkr" in frame:
        amount = (frame["amount_pkr"].astype("string")
                  .str.replace(",", "", regex=False)
                  .str.replace(r"(?i)\bPKR\b|\bRS\.?\b", "", regex=True).str.strip())
        frame["amount_pkr"] = pd.to_numeric(amount, errors="coerce")
        actions.append("Standardized payment amounts to numeric PKR values.")
    _clean_dates(frame, ("paid_at",))
    if "paid_at" in frame:
        actions.append("Parsed payment timestamps as ISO calendar dates.")


_CLEANERS: dict[str, Callable[[pd.DataFrame, list[str]], None]] = {
    "bookings": _clean_bookings,
    "customers": _clean_customers,
    "payments": _clean_payments,
}


def clean_dataset(name: str) -> CleaningResult:
    """Clean one source dataset without mutating it on disk."""
    if name not in _CLEANERS:
        raise ValueError(f"Unknown Sahulat dataset: {name}")
    source = _read_source(name)
    input_rows = len(source)
    missing_before = int(source.isna().sum().sum())
    duplicate_count = int(source.duplicated().sum())
    frame = source.drop_duplicates().copy()
    actions = [f"Removed {duplicate_count:,} exact duplicate row(s)." if duplicate_count else "No exact duplicate rows found."]
    _CLEANERS[name](frame, actions)
    normalized_duplicates = int(frame.duplicated().sum())
    if normalized_duplicates:
        frame = frame.drop_duplicates().copy()
        duplicate_count += normalized_duplicates
        actions.append(f"Removed {normalized_duplicates:,} additional duplicate row(s) revealed by standardization.")
    return CleaningResult(
        frame=frame, input_rows=input_rows,
        duplicates_removed=duplicate_count, missing_before=missing_before,
        missing_after=int(frame.isna().sum().sum()), actions=actions,
    )


def clean_all(*, write: bool = True) -> dict[str, CleaningResult]:
    """Clean all three assignment datasets; optionally refresh their CSV exports."""
    results = {name: clean_dataset(name) for name in _CLEANERS}
    if write:
        for name, result in results.items():
            result.frame.to_csv(ROOT / f"{name}_cleaned.csv", index=False)
    return results


def main() -> None:
    for name, result in clean_all().items():
        print(f"\n{name} dataset: {result.input_rows:,} -> {len(result.frame):,} rows; {len(result.frame.columns)} columns")
        for action in result.actions:
            print(f"  - {action}")
        print(f"  - Missing cells: {result.missing_before:,} -> {result.missing_after:,}")
        print(f"  - Output: {name.lower()}_cleaned.csv")


if __name__ == "__main__":
    main()
