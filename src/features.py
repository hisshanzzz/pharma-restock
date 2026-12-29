"""Turn daily sales into the numbers the predictor learns from.

Run from the project folder: python src/features.py
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).parent.parent / "data"
DAYS_AHEAD = 14     # we want the total sales for the next 14 days


def features_for_one(sku, rows):
    """Build the features for one medicine."""
    rows = rows.set_index("date").sort_index()

    # put the closed days back in, so 7 rows always means 7 real days
    every_day = pd.date_range(rows.index.min(), rows.index.max(), name="date")
    sold = rows["units_sold"].reindex(every_day, fill_value=0)

    table = pd.DataFrame(index=every_day)
    table["sku"] = sku

    # what we know when the shop closes today
    table["last_7"] = sold.rolling(7).sum()
    table["last_14"] = sold.rolling(14).sum()
    table["last_28"] = sold.rolling(28).sum()

    # what we want to predict: starts tomorrow, so today is not in it
    table["next_14"] = sold.rolling(DAYS_AHEAD).sum().shift(-DAYS_AHEAD)
    return table.reset_index()


def build_features(sales):
    """Build the features for every medicine."""
    tables = []
    for sku, rows in sales.groupby("sku"):
        tables.append(features_for_one(sku, rows))

    features = pd.concat(tables, ignore_index=True)

    # the first 27 days do not have 28 days of history yet
    return features.dropna(subset=["last_28"])


if __name__ == "__main__":
    sales = pd.read_csv(DATA / "sales.csv", parse_dates=["date"])
    features = build_features(sales)
    features.to_csv(DATA / "features.csv", index=False)

    print("Rows:", len(features))
    print("Rows with a known answer:", features["next_14"].notna().sum())
