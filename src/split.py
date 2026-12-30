"""Split the features into a training part and a test part, by time.

Run from the project folder: python src/split.py
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).parent.parent / "data"
DAYS_AHEAD = 14     # each answer covers the next 14 days


def time_split(features, test_days=28):
    """Train on the older days, test on the newest days."""
    # the newest rows have no answer yet, so we cannot score them
    known = features.dropna(subset=["next_14"])

    last_test = known["date"].max()
    first_test = last_test - pd.Timedelta(days=test_days - 1)

    # leave a gap, so no training answer uses sales from a test answer
    last_train = first_test - pd.Timedelta(days=DAYS_AHEAD)

    train = known[known["date"] <= last_train]
    test = known[known["date"] >= first_test]
    return train, test


if __name__ == "__main__":
    features = pd.read_csv(DATA / "features.csv", parse_dates=["date"])
    train, test = time_split(features)

    print("Train:", train["date"].min().date(), "to", train["date"].max().date())
    print("Test: ", test["date"].min().date(), "to", test["date"].max().date())
    print("Train rows:", len(train))
    print("Test rows:", len(test))
