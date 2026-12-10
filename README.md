# What did the S&P 500 really earn a Czech investor?

Every chart of the S&P 500 is in US dollars. A Czech investor buys with crowns and spends crowns,
so two things sit between the chart and the wallet: the **exchange rate** and **inflation**.

This project joins three public data sources and answers one question:
**how much did an S&P 500 fund earn in Czech crowns, after inflation?**

The full analysis with code is in [analysis.ipynb](analysis.ipynb).

## Findings

Data from May 2019, when the fund started, to October 2026 (90 months).

### One fund, three answers

| Period | USD | CZK | CZK after inflation |
| --- | --- | --- | --- |
| Last year | +12.1 % | +16.1 % | +13.7 % |
| Last 2 years | +35.3 % | +26.8 % | +21.4 % |
| Last 5 years | +75.1 % | +73.1 % | +27.3 % |
| Since May 2019 | +191.4 % | +174.5 % | +85.8 % |

- **Over the last five years, inflation took most of the gain.** The fund returned 11.6 % a year in crowns,
  but only 4.9 % a year after Czech inflation.
- **The exchange rate works both ways.** Over the last year the dollar gained 3.6 % against the crown, which helped.
  Over the last two years it lost 6.3 %, which cost a Czech investor about a quarter of the dollar return.

![Growth of 100 in three units](img/growth.png)

### Investing 10,000 CZK every month

| Months | Paid in | Value | Profit | Profit after inflation |
| --- | --- | --- | --- | --- |
| 12 | 120,000 | 132,159 | +12,159 (+10.1 %) | +10,722 (+8.8 %) |
| 24 | 240,000 | 280,157 | +40,157 (+16.7 %) | +35,310 (+14.4 %) |
| 60 | 600,000 | 887,178 | +287,178 (+47.9 %) | +235,933 (+36.2 %) |

### Two good years are not a rule

Repeating the same 24-month plan for every possible starting month gives 67 two-year periods.
**27 % of them ended in a loss after inflation.** The worst lost 19.6 %, the median gained 9.7 %, the best gained 34.1 %.

![Every 24-month plan](img/two_year_plans.png)

## Data

| Data | Source |
| --- | --- |
| Daily price of Vanguard S&P 500 UCITS ETF (VUAA, USD, accumulating), London Stock Exchange | Yahoo Finance chart endpoint |
| Daily USD/CZK exchange rate | [Czech National Bank](https://www.cnb.cz/cs/financni-trhy/devizovy-trh/kurzy-devizoveho-trhu/kurzy-devizoveho-trhu/) |
| Czech consumer prices, HICP, 2015 = 100 | [Eurostat, prc_hicp_minr](https://ec.europa.eu/eurostat/databrowser/view/prc_hicp_minr/default/table) |

I use the price of the fund I hold rather than the index. Its price already includes reinvested dividends
and the fund's fee. For each month I take the price and the exchange rate from its last trading day.

## What this does not include

- Broker fees and currency conversion fees.
- Taxes.
- Real purchase dates: the analysis uses month-end prices and month-end exchange rates.
- The national CPI: Eurostat's harmonised index differs slightly from the Czech Statistical Office's figure.
- The future: the data covers only the years since 2019, an unusually good period for US stocks.

This is an analysis of past data, not investment advice.

## How to run

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows; on Linux and macOS: source .venv/bin/activate
pip install -r requirements.txt

python fetch.py                   # downloads raw data into data/raw (add --refresh to update)
jupyter notebook analysis.ipynb
```

## Files

```
fetch.py         downloads the three data sources
data.py          reads them and joins them into one row per month
analysis.ipynb   the analysis, with charts
analysis.py      the same notebook as plain text, for readable diffs
```
