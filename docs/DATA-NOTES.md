# Data notes

One row is one medicine on one day.

| Column | Meaning |
|---|---|
| date | The day of the sales |
| sku | The medicine name |
| units_sold | Units sold on that day only |
| stock_on_hand | Units left on the shelf at the end of the day |
| unit_cost_lkr | What one unit costs the shop, in rupees |

## Rules

- The forecast is for future days only.
- The target is the total units sold over the next 14 days.
- A missing date can mean the shop was closed. It does not mean zero demand.
- If stock_on_hand is 0, customers may have wanted more than we sold.
- No customer or patient details belong in this file.
