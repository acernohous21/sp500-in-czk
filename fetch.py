"""
Downloads the three raw data sources into data/raw.

Files that already exist are kept, so the analysis is repeatable and works offline.
Run `python fetch.py --refresh` to download everything again.
"""
import sys
import time
from datetime import date
from pathlib import Path

import requests

RAW = Path(__file__).parent / "data" / "raw"

# Vanguard S&P 500 UCITS ETF (USD, accumulating), London Stock Exchange, launched in May 2019.
# An accumulating ETF reinvests dividends, so its price already includes them and the fund's fee.
# Daily prices from 1 January 2019 (period1 and period2 are Unix timestamps).
ETF_URL = ("https://query1.finance.yahoo.com/v8/finance/chart/VUAA.L"
           "?period1=1546300800&period2={now}&interval=1d")

# Czech National Bank: official daily exchange rates, one file per year.
CNB_URL = ("https://www.cnb.cz/cs/financni-trhy/devizovy-trh/kurzy-devizoveho-trhu/"
           "kurzy-devizoveho-trhu/rok.txt?rok={year}")

# Eurostat: harmonised index of consumer prices for Czechia, monthly, 2015 = 100.
CPI_URL = ("https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/prc_hicp_minr/"
           "M.I15.TOTAL.CZ?format=SDMX-CSV&startPeriod=2010-01")

# Yahoo rejects requests without a browser-like User-Agent.
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def download(url: str, path: Path, refresh: bool) -> None:
    if path.exists() and not refresh:
        return
    response = requests.get(url, headers=HEADERS, timeout=30)
    response.raise_for_status()
    path.write_text(response.text, encoding="utf-8")
    print(f"downloaded {path.name}")


def main() -> None:
    refresh = "--refresh" in sys.argv
    RAW.mkdir(parents=True, exist_ok=True)

    download(ETF_URL.format(now=int(time.time())), RAW / "etf_vuaa.json", refresh)
    download(CPI_URL, RAW / "cpi_cz.csv", refresh)
    for year in range(2010, date.today().year + 1):
        download(CNB_URL.format(year=year), RAW / f"cnb_{year}.txt", refresh)


if __name__ == "__main__":
    main()
