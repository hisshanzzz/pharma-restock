"""Build a small synthetic sales history for one pretend pharmacy.

Nothing here is real. The prices, sales and stock are made up.
Run from the project folder: python data/make_sales.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

# medicine: (average units sold per day, cost of one unit in LKR)
MEDICINES = {
    "paracetamol": (30, 5.0),
    "amoxicillin": (12, 22.0),
    "ors": (8, 60.0),
    "cetirizine": (10, 9.0),
    "metformin": (18, 11.0),
    "vitamin-c": (15, 14.0),
}

START = "2026-02-01"
CALENDAR_DAYS = 202
CLOSED = pd.to_datetime(["2026-04-13", "2026-04-14"])   # New Year, shop shut
FESTIVAL = pd.date_range("2026-04-06", "2026-04-12")    # busy week before it

DELIVERY_EVERY = 14   # the supplier comes every 14 days
FIRST_DELIVERY = 3    # day 3 is a Wednesday, so every delivery is too
OUT_FILE = Path(__file__).parent / "sales.csv"


def demand_for(day, average, rng):
    """How many units customers want on this day."""
    level = average
    if day.weekday() >= 5:      # 5 is Saturday, 6 is Sunday
        level = level * 1.3
    if day in FESTIVAL:
        level = level * 2
    return rng.poisson(level)


def make_sales(seed=42):
    rng = np.random.default_rng(seed)
    all_days = pd.date_range(START, periods=CALENDAR_DAYS)
    rows = []

    for sku, (average, cost) in MEDICINES.items():
        shelf_target = average * 18     # the manager fills up to about 18 days
        stock = shelf_target

        for number, day in enumerate(all_days):
            if number % DELIVERY_EVERY == FIRST_DELIVERY:
                # the manager guesses, so the delivery is never perfect
                guess = shelf_target * rng.uniform(0.7, 1.1)
                stock = max(stock, int(guess))

            if day in CLOSED:
                continue                # shut, so there is no row at all

            wanted = demand_for(day, average, rng)
            sold = min(wanted, stock)   # you cannot sell what you do not have
            stock = stock - sold
            rows.append([day.date(), sku, sold, stock, cost])

    columns = ["date", "sku", "units_sold", "stock_on_hand", "unit_cost_lkr"]
    return pd.DataFrame(rows, columns=columns)


if __name__ == "__main__":
    sales = make_sales()
    sales.to_csv(OUT_FILE, index=False)
    print(len(sales))
