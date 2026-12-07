"""Refresh the cleaned datasets consumed by the Sahulat dashboard."""
from data_cleaning import clean_all


if __name__ == "__main__":
    for name, result in clean_all().items():
        print(f"{name}: {result.input_rows:,} -> {len(result.frame):,} rows; "
              f"{len(result.frame.columns)} columns; "
              f"{result.missing_after:,} missing cells")
