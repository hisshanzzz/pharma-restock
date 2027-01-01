"""Score two simple guesses before training a real model.

Run from the project folder: python src/baseline.py
"""
from pathlib import Path

import pandas as pd

from split import time_split

ROOT = Path(__file__).parent.parent


def mean_error(actual, guess):
    """Average miss in units. Lower is better."""
    return (actual - guess).abs().mean()


def baseline_guesses(rows):
    """Two guesses a manager could make with a calculator."""
    return {
        "same as last 14 days": rows["last_14"],
        "half of last 28 days": rows["last_28"] / 2,
    }


if __name__ == "__main__":
    features = pd.read_csv(ROOT / "data" / "features.csv", parse_dates=["date"])
    train, test = time_split(features)
    is_paracetamol = test["sku"] == "paracetamol"

    lines = ["Average miss on the test set, in units over 14 days"]
    for name, guess in baseline_guesses(test).items():
        overall = mean_error(test["next_14"], guess)
        paracetamol = mean_error(
            test.loc[is_paracetamol, "next_14"], guess[is_paracetamol]
        )
        lines.append(f"{name}: all {overall:.1f}, paracetamol {paracetamol:.1f}")

    report = "\n".join(lines)
    print(report)

    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "baseline_mae.txt").write_text(report + "\n")
