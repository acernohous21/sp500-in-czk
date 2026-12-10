"""
Reads the raw files and joins them into one table with a row per month:

    month | price_usd | usd_czk | cpi | price_czk
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

RAW = Path(__file__).parent / "data" / "raw"


def load_etf_prices() -> dict[str, float]:
    """ETF closing price in USD on the last trading day of each month, keyed by month ('2024-03')."""
    result = json.loads((RAW / "etf_vuaa.json").read_text(encoding="utf-8"))["chart"]["result"][0]
    timestamps = result["timestamp"]
    closes = result["indicators"]["quote"][0]["close"]

    prices = {}
    for timestamp, close in zip(timestamps, closes):
        if close is None:
            continue  # a day with no trading data
        # Timestamps are in UTC. Shifting by 12 hours keeps a bar stamped around midnight
        # London time on the correct calendar day.
        day = datetime.fromtimestamp(timestamp, tz=timezone.utc) + timedelta(hours=12)
        # Days are in order, so the last value written for a month is its month-end price.
        prices[day.strftime("%Y-%m")] = close
    return prices


def load_usd_czk() -> dict[str, float]:
    """USD/CZK rate on the last trading day of each month, from the Czech National Bank yearly files.

    File format: a header 'Datum|1 AUD|...|1 USD|...', then one line per day with decimal commas.
    """
    rates = {}
    for path in sorted(RAW.glob("cnb_*.txt")):
        usd_column = None
        for line in path.read_text(encoding="utf-8").splitlines():
            cells = line.split("|")
            if line.startswith("Datum"):
                # The header can repeat inside a file when the list of currencies changes.
                usd_column = next(i for i, cell in enumerate(cells) if cell.endswith(" USD"))
                continue
            if usd_column is None or len(cells) <= usd_column or cells[usd_column] == "":
                continue
            day, month, year = cells[0].split(".")
            # Days are in order, so the last value written for a month is its month-end rate.
            rates[f"{year}-{month}"] = float(cells[usd_column].replace(",", "."))
    return rates


def load_cpi() -> dict[str, float]:
    """Czech consumer price index (2015 = 100), keyed by month."""
    table = pd.read_csv(RAW / "cpi_cz.csv")
    return dict(zip(table["TIME_PERIOD"], table["OBS_VALUE"]))


def load_months() -> pd.DataFrame:
    """One row per month, only for months where all three sources have a value."""
    prices, rates, cpi = load_etf_prices(), load_usd_czk(), load_cpi()

    rows = []
    for month in sorted(prices):
        if month in rates and month in cpi:
            rows.append({
                "month": month,
                "price_usd": prices[month],
                "usd_czk": rates[month],
                "cpi": cpi[month],
            })

    table = pd.DataFrame(rows)
    table["price_czk"] = table["price_usd"] * table["usd_czk"]
    return table
