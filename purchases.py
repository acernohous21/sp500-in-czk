"""
Evaluates a list of real purchases: what was paid, what it is worth today, and the profit
before and after inflation.

Use it from the notebook, or directly:

    python purchases.py my_purchases.csv

The CSV has two columns, the day of the purchase and the amount in crowns:

    date,amount_czk
    2025-06-16,10000
    2025-08-04,15000
"""
import sys

import pandas as pd

from data import load_days


def load_purchases(path: str) -> list[tuple[str, float]]:
    table = pd.read_csv(path, comment="#")   # lines starting with # are notes
    return list(zip(table["date"].astype(str), table["amount_czk"].astype(float)))


def evaluate_purchases(days: pd.DataFrame, purchases: list[tuple[str, float]]) -> dict:
    """Buy the fund on each purchase day and value everything at the latest price.

    If a purchase day is not a trading day (a weekend or a holiday),
    the first trading day after it is used.
    """
    today = days.iloc[-1]
    units = 0.0         # how many units of the fund I own
    paid = 0.0          # crowns I have sent
    paid_today = 0.0    # the same payments in today's crowns

    for date, amount in purchases:
        on_or_after = days[days["date"] >= date]
        if on_or_after.empty:
            raise ValueError(f"No price data on or after {date}")
        day = on_or_after.iloc[0]

        units += amount / day.price_czk
        paid += amount
        paid_today += amount * today.cpi / day.cpi

    value = units * today.price_czk
    return {
        "as_of": today.date,
        "purchases": len(purchases),
        "paid": paid,
        "value": value,
        "profit": value - paid,
        "profit_pct": value / paid - 1,
        "paid_today": paid_today,
        "profit_real": value - paid_today,
        "profit_real_pct": value / paid_today - 1,
    }


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else "my_purchases.csv"
    result = evaluate_purchases(load_days(), load_purchases(path))

    def crowns(value: float, sign: bool = False) -> str:
        return f"{value:+,.0f}".replace(",", " ") if sign else f"{value:,.0f}".replace(",", " ")

    print(f"Purchases:              {result['purchases']}")
    print(f"Paid in:                {crowns(result['paid']):>10} CZK")
    print(f"Value on {result['as_of']}:    {crowns(result['value']):>10} CZK")
    print(f"Profit:                 {crowns(result['profit'], True):>10} CZK  ({result['profit_pct']:+.1%})")
    print(f"Profit after inflation: {crowns(result['profit_real'], True):>10} CZK  ({result['profit_real_pct']:+.1%})")


if __name__ == "__main__":
    main()
