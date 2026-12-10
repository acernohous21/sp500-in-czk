# ---
# jupyter:
#   jupytext:
#     formats: ipynb,py:percent
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # What did the S&P 500 really earn a Czech investor?
#
# Every chart of the S&P 500 is in US dollars. I buy it with Czech crowns and I spend crowns,
# so the dollar number is not my number. Two things sit between them:
#
# 1. **The exchange rate.** If the dollar gets cheaper while I hold the fund, I lose part of the gain.
# 2. **Inflation.** Crowns I get back later buy less than the crowns I put in.
#
# This notebook joins three public data sources to answer one question:
# **how much did an S&P 500 fund earn in crowns, after inflation?**
#
# | Data | Source |
# |---|---|
# | Price of Vanguard S&P 500 UCITS ETF (VUAA, USD, accumulating) | Yahoo Finance |
# | USD/CZK exchange rate | Czech National Bank |
# | Czech consumer prices (HICP, 2015 = 100) | Eurostat |
#
# I use the price of the fund I hold rather than the index itself.
# Its price already includes reinvested dividends and the fund's fee. The fund started in May 2019,
# so that is where the data begins.

# %%
import matplotlib.pyplot as plt
import pandas as pd

from data import load_months

BLUE, ORANGE, AQUA, GREY, INK, MUTED = "#257de0", "#f47230", "#00b894", "#c2c2c2", "#0b0b0b", "#5f5f5f"
plt.rcParams.update({
    "figure.dpi": 110, "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": GREY, "axes.grid": True, "grid.color": "#e7e7e7", "axes.axisbelow": True,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.titleweight": "bold", "axes.titlelocation": "left",
})

months = load_months()
first, last = months.iloc[0], months.iloc[-1]
print(f"{len(months)} months, {first.month} to {last.month}")
months.tail(3)

# %% [markdown]
# One row per month. `price_czk` is the dollar price multiplied by the exchange rate.
# The table ends at the last month for which all three sources have data.

# %% [markdown]
# ## 1. The same investment in three units
#
# For any two months, the return is `end / start - 1`. I compute it three times:
#
# - **USD:** from the dollar price. This is the number everybody quotes.
# - **CZK:** from the price converted to crowns.
# - **CZK after inflation:** the crown return divided by how much prices rose in the meantime.

# %%
def returns_between(start, end):
    """Total return between two rows of the table, in three units."""
    usd = end.price_usd / start.price_usd - 1
    czk = end.price_czk / start.price_czk - 1
    inflation = end.cpi / start.cpi - 1
    czk_real = (1 + czk) / (1 + inflation) - 1
    return usd, czk, czk_real


def per_year(total_return, years):
    """Turn a total return into an average yearly return (compound growth)."""
    return (1 + total_return) ** (1 / years) - 1


whole_period = (len(months) - 1) / 12   # length of the data in years

rows = []
for years in [1, 2, 5, whole_period]:
    start = months.iloc[-1 - round(12 * years)]   # the row `years` years before the last one
    usd, czk, czk_real = returns_between(start, last)
    rows.append({
        "years": f"{round(years, 1):g}", "from": start.month, "USD/CZK at start": start.usd_czk,
        "USD": usd, "CZK": czk, "CZK after inflation": czk_real,
        "USD per year": per_year(usd, years),
        "CZK per year": per_year(czk, years),
        "CZK after inflation per year": per_year(czk_real, years),
    })

periods = pd.DataFrame(rows).set_index("years")
periods.drop(columns="USD/CZK at start").style.format(
    {c: "{:+.1%}" for c in periods.columns if c not in ("from", "USD/CZK at start")})

# %% [markdown]
# The three numbers can be far apart. When the dollar gets cheaper against the crown, the crown return
# is lower than the dollar return, and the other way round. Inflation then takes a further part.

# %%
# Growth of 100 invested at the start, in each unit.
growth = pd.DataFrame({
    "USD": months.price_usd / first.price_usd * 100,
    "CZK": months.price_czk / first.price_czk * 100,
    "CZK after inflation": (months.price_czk / first.price_czk) / (months.cpi / first.cpi) * 100,
})
growth.index = pd.to_datetime(months.month)

fig, ax = plt.subplots(figsize=(9, 4.6))
for column, color in zip(growth.columns, [GREY, BLUE, ORANGE]):
    ax.plot(growth.index, growth[column], color=color, lw=2.2)
    ax.annotate(f" {column}: {growth[column].iloc[-1]:,.0f}", (growth.index[-1], growth[column].iloc[-1]),
                va="center", color=INK, fontsize=9)
ax.set_xlim(growth.index[0], growth.index[-1] + pd.DateOffset(months=22))
ax.set_ylabel(f"Value of 100 invested in {first.month}")
ax.set_title("One fund, three answers")
fig.tight_layout()
fig.savefig("img/growth.png", dpi=160)
plt.show()

# %% [markdown]
# ## 2. How much of this is the exchange rate?
#
# The crown return is the dollar return combined with the change in the exchange rate:
#
# `(1 + CZK return) = (1 + USD return) × (1 + change in USD/CZK)`

# %%
fx = periods[["from", "USD/CZK at start"]].copy()
fx["USD/CZK at end"] = last.usd_czk
fx["dollar change"] = fx["USD/CZK at end"] / fx["USD/CZK at start"] - 1
fx.style.format({"USD/CZK at start": "{:.2f}", "USD/CZK at end": "{:.2f}", "dollar change": "{:+.1%}"})

# %%
fig, ax = plt.subplots(figsize=(9, 3.4))
ax.plot(growth.index, months.usd_czk, color=BLUE, lw=2)
ax.set_ylabel("Crowns per 1 US dollar")
ax.set_title(f"The dollar moved between {months.usd_czk.min():.0f} and {months.usd_czk.max():.0f} crowns")
fig.tight_layout()
fig.savefig("img/usd_czk.png", dpi=160)
plt.show()
print(f"lowest {months.usd_czk.min():.2f}, highest {months.usd_czk.max():.2f}")

# %% [markdown]
# ## 3. My case: a fixed amount every month
#
# I do not invest one lump sum. I send the same amount every month, so each payment buys at a different
# price and a different exchange rate, and each has been invested for a different length of time.
#
# The simulation is a plain loop over the months:
#
# - every month, buy `amount / price_czk` units of the fund,
# - at the end, the value is `units × latest price`,
# - to account for inflation, convert each payment to today's crowns: `amount × CPI today / CPI then`.

# %%
MONTHLY_AMOUNT = 10_000   # crowns per month


def invest_monthly(table, amount, n_months):
    """Invest `amount` crowns at the end of each of the last `n_months` months of `table`."""
    today = table.iloc[-1]
    units = 0.0             # how many units of the fund I own
    paid = 0.0              # crowns I have sent
    paid_today = 0.0        # the same payments in today's crowns
    history = []

    for row in table.tail(n_months).itertuples():
        units += amount / row.price_czk
        paid += amount
        paid_today += amount * today.cpi / row.cpi
        history.append({"month": row.month, "paid": paid, "value": units * row.price_czk})

    value = units * today.price_czk
    return {
        "months": n_months,
        "paid": paid,
        "value": value,
        "profit": value - paid,
        "profit %": value / paid - 1,
        "paid in today's crowns": paid_today,
        "profit after inflation": value - paid_today,
        "profit after inflation %": value / paid_today - 1,
    }, pd.DataFrame(history)


results = []
for n_months in [12, 24, 60, len(months)]:
    summary, _ = invest_monthly(months, MONTHLY_AMOUNT, n_months)
    results.append(summary)

plan = pd.DataFrame(results).set_index("months")
plan.style.format({
    "paid": "{:,.0f}", "value": "{:,.0f}", "profit": "{:+,.0f}", "profit %": "{:+.1%}",
    "paid in today's crowns": "{:,.0f}", "profit after inflation": "{:+,.0f}", "profit after inflation %": "{:+.1%}",
})

# %% [markdown]
# The 24-month row is roughly my own situation.

# %%
mine, history = invest_monthly(months, MONTHLY_AMOUNT, 24)
history.index = pd.to_datetime(history.month)

fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(history.index, history.paid, color=GREY, lw=2.2)
ax.plot(history.index, history.value, color=BLUE, lw=2.2)
ax.annotate(f" paid in: {mine['paid']:,.0f} CZK", (history.index[-1], history.paid.iloc[-1]), va="center", fontsize=9)
ax.annotate(f" value: {mine['value']:,.0f} CZK", (history.index[-1], history.value.iloc[-1]), va="center", fontsize=9)
ax.set_xlim(history.index[0], history.index[-1] + pd.DateOffset(months=6))
ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
ax.set_title(f"{MONTHLY_AMOUNT:,} CZK a month for the last 24 months")
fig.tight_layout()
fig.savefig("img/monthly_24.png", dpi=160)
plt.show()

print(f"Paid in:                {mine['paid']:>10,.0f} CZK")
print(f"Value:                  {mine['value']:>10,.0f} CZK")
print(f"Profit:                 {mine['profit']:>+10,.0f} CZK  ({mine['profit %']:+.1%})")
print(f"Profit after inflation: {mine['profit after inflation']:>+10,.0f} CZK  ({mine['profit after inflation %']:+.1%})")

# %% [markdown]
# ## 4. Was the last two years typical?
#
# Two good years say little about the next two. To see the range, I repeat the same 24-month plan
# for every possible starting month in the data and look at how each one ended.

# %%
outcomes = []
for end in range(24, len(months) + 1):
    window = months.iloc[:end]                    # pretend the data ended here
    summary, _ = invest_monthly(window, MONTHLY_AMOUNT, 24)
    outcomes.append({
        "end": window.iloc[-1].month,
        "profit %": summary["profit %"],
        "profit after inflation %": summary["profit after inflation %"],
    })
outcomes = pd.DataFrame(outcomes)

real = outcomes["profit after inflation %"]
print(f"{len(outcomes)} two-year periods")
print(f"ended in a loss after inflation: {(real < 0).mean():.0%}")
print(f"worst {real.min():+.1%}   median {real.median():+.1%}   best {real.max():+.1%}")
print(f"the latest one: {real.iloc[-1]:+.1%}")

# %%
fig, ax = plt.subplots(figsize=(9, 3.6))
ends = pd.to_datetime(outcomes.end)
ax.bar(ends, real * 100, width=25, color=[ORANGE if v < 0 else BLUE for v in real])
ax.axhline(0, color=INK, lw=0.8)
ax.yaxis.set_major_formatter(lambda v, _: f"{v:+.0f} %")
ax.set_xlabel("Month in which the two-year plan ended")
ax.set_title(f"Profit after inflation of every 24-month plan since {first.month[:4]}")
fig.tight_layout()
fig.savefig("img/two_year_plans.png", dpi=160)
plt.show()

# %% [markdown]
# ## What this does not include
#
# - **Broker fees and currency conversion fees.** They depend on the broker.
# - **Taxes.** Not modelled.
# - **My real purchase dates.** I use month-end prices and month-end exchange rates, not the days I actually bought.
# - **The national inflation figure.** I use Eurostat's harmonised index (HICP). The Czech Statistical Office's own CPI differs slightly.
# - **The future.** The data covers only the years since the fund started in 2019, a period that was unusually good for US stocks.
#
# This is an analysis of past data, not investment advice.
