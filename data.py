"""
Reads the raw files and joins them into tables:

    load_months()  one row per month:  month | price_usd | usd_czk | cpi | price_czk
    load_days()    one row per trading day, same columns plus the date
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

RAW = Path(__file__).parent / "data" / "raw"


def load_etf_daily() -> dict[str, float]:
    """ETF closing price in USD for every trading day, keyed by date ('2024-03-28')."""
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
        prices[day.strftime("%Y-%m-%d")] = close
    return prices


def load_usd_czk_daily() -> dict[str, float]:
    """USD/CZK rate for every day the Czech National Bank published one, keyed by date.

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
            rates[f"{year}-{month}-{day}"] = float(cells[usd_column].replace(",", "."))
    return rates


def load_cpi() -> dict[str, float]:
    """Czech consumer price index (2015 = 100), keyed by month ('2024-03')."""
    table = pd.read_csv(RAW / "cpi_cz.csv")
    return dict(zip(table["TIME_PERIOD"], table["OBS_VALUE"]))


def last_of_month(daily: dict[str, float]) -> dict[str, float]:
    """Keep one value per month: the one from its last day.

    Going through the days in order, each day overwrites the previous one under the same month key.
    """
    monthly = {}
    for day in sorted(daily):
        monthly[day[:7]] = daily[day]
    return monthly


def load_months() -> pd.DataFrame:
    """One row per month, only for months where all three sources have a value."""
    prices = last_of_month(load_etf_daily())
    rates = last_of_month(load_usd_czk_daily())
    cpi = load_cpi()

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


def load_days() -> pd.DataFrame:
    """One row per trading day of the fund.

    The exchange rate is the latest one published on or before that day.
    The price index is the one for that month; for the newest months, where it is not
    published yet, the latest available value is used.
    """
    prices, rates, cpi = load_etf_daily(), load_usd_czk_daily(), load_cpi()
    latest_cpi = cpi[max(cpi)]

    rows = []
    rate = None
    rate_days = sorted(rates)
    next_rate = 0
    for day in sorted(prices):
        # move forward through the exchange rates up to this day
        while next_rate < len(rate_days) and rate_days[next_rate] <= day:
            rate = rates[rate_days[next_rate]]
            next_rate += 1
        if rate is None:
            continue
        rows.append({
            "date": day,
            "price_usd": prices[day],
            "usd_czk": rate,
            "cpi": cpi.get(day[:7], latest_cpi),
        })

    table = pd.DataFrame(rows)
    table["price_czk"] = table["price_usd"] * table["usd_czk"]
    return table
