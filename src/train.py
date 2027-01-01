"""Train the model and compare it with the two simple guesses.

Run from the project folder: python src/train.py
"""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

from baseline import baseline_guesses, mean_error
from split import time_split

ROOT = Path(__file__).parent.parent
COLUMNS = ["last_7", "last_14", "last_28"]   # what the model is allowed to see


def train_model(train):
    """Learn next_14 from the recent sales totals."""
    model = HistGradientBoostingRegressor(random_state=42)
    model.fit(train[COLUMNS], train["next_14"])
    return model


if __name__ == "__main__":
    features = pd.read_csv(ROOT / "data" / "features.csv", parse_dates=["date"])
    train, test = time_split(features)
    model = train_model(train)

    guesses = baseline_guesses(test)
    guesses["model"] = pd.Series(model.predict(test[COLUMNS]), index=test.index)
    is_paracetamol = test["sku"] == "paracetamol"

    lines = ["Average miss on the test set, in units over 14 days"]
    for name, guess in guesses.items():
        overall = mean_error(test["next_14"], guess)
        paracetamol = mean_error(
            test.loc[is_paracetamol, "next_14"], guess[is_paracetamol]
        )
        lines.append(f"{name}: all {overall:.1f}, paracetamol {paracetamol:.1f}")

    report = "\n".join(lines)
    print(report)

    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "model_mae.txt").write_text(report + "\n")

    (ROOT / "models").mkdir(exist_ok=True)
    joblib.dump(model, ROOT / "models" / "reorder_model.joblib")
