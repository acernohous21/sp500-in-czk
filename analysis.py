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
# # Kolik S&P 500 doopravdy vydělal českému investorovi?
#
# Každý graf S&P 500 je v amerických dolarech. Já ho kupuju za koruny a v korunách utrácím,
# takže dolarové číslo není moje číslo. Mezi nimi stojí dvě věci:
#
# 1. **Kurz.** Když dolar během držení fondu zlevní, o část zisku přijdu.
# 2. **Inflace.** Koruny, které dostanu později, mají menší kupní sílu než ty, které jsem vložil.
#
# Tenhle notebook spojuje tři veřejné zdroje dat a odpovídá na jednu otázku:
# **kolik fond na S&P 500 vydělal v korunách po inflaci?**
#
# | Data | Zdroj |
# |---|---|
# | Cena fondu Vanguard S&P 500 UCITS ETF (VUAA, USD, akumulační) | Yahoo Finance |
# | Kurz USD/CZK | Česká národní banka |
# | České spotřebitelské ceny (HICP, 2015 = 100) | Eurostat |
#
# Používám cenu fondu, který sám držím, ne index. V ceně fondu jsou už započtené reinvestované
# dividendy i poplatek fondu. Fond vznikl v květnu 2019, takže tam data začínají.

# %%
import matplotlib.pyplot as plt
import pandas as pd

from data import load_days, load_months
from purchases import evaluate_purchases, load_purchases

BLUE, ORANGE, GREY, INK, MUTED = "#257de0", "#f47230", "#c2c2c2", "#0b0b0b", "#5f5f5f"
plt.rcParams.update({
    "figure.dpi": 110, "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": GREY, "axes.grid": True, "grid.color": "#e7e7e7", "axes.axisbelow": True,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.titleweight": "bold", "axes.titlelocation": "left",
})


def pct(value):
    """0.1234 -> '+12,3 %'"""
    return f"{value * 100:+.1f} %".replace(".", ",")


def kc(value, sign=False):
    """1234567.8 -> '1 234 568 Kč'"""
    text = f"{value:+,.0f}" if sign else f"{value:,.0f}"
    return text.replace(",", " ") + " Kč"


months = load_months()
first, last = months.iloc[0], months.iloc[-1]
print(f"{len(months)} měsíců, {first.month} až {last.month}")
months.tail(3)

# %% [markdown]
# Jeden řádek je jeden měsíc. Cena i kurz jsou z posledního obchodního dne měsíce,
# `price_czk` je dolarová cena vynásobená kurzem.
# Tabulka končí posledním měsícem, pro který mají data všechny tři zdroje.

# %% [markdown]
# ## 1. Stejná investice ve třech jednotkách
#
# Výnos mezi dvěma měsíci je `konec / začátek - 1`. Počítám ho třikrát:
#
# - **USD:** z dolarové ceny. To je číslo, které uvádí každý.
# - **CZK:** z ceny přepočtené na koruny.
# - **CZK po inflaci:** korunový výnos vydělený tím, o kolik mezitím vzrostly ceny.

# %%
def returns_between(start, end):
    """Celkový výnos mezi dvěma řádky tabulky ve třech jednotkách."""
    usd = end.price_usd / start.price_usd - 1
    czk = end.price_czk / start.price_czk - 1
    inflation = end.cpi / start.cpi - 1
    czk_real = (1 + czk) / (1 + inflation) - 1    # inflace se dělí, neodčítá
    return usd, czk, czk_real


def per_year(total_return, years):
    """Převede celkový výnos na průměrný roční (složené úročení)."""
    return (1 + total_return) ** (1 / years) - 1


whole_period = (len(months) - 1) / 12   # délka dat v letech

rows = []
for years in [1, 2, 5, whole_period]:
    start = months.iloc[-1 - round(12 * years)]   # řádek o `years` let před posledním
    usd, czk, czk_real = returns_between(start, last)
    rows.append({
        "let": f"{round(years, 1):g}".replace(".", ","), "od": start.month, "kurz na začátku": start.usd_czk,
        "USD": usd, "CZK": czk, "CZK po inflaci": czk_real,
        "USD ročně": per_year(usd, years),
        "CZK ročně": per_year(czk, years),
        "CZK po inflaci ročně": per_year(czk_real, years),
    })

periods = pd.DataFrame(rows).set_index("let")
periods.drop(columns="kurz na začátku").style.format(
    {c: pct for c in periods.columns if c not in ("od", "kurz na začátku")})

# %% [markdown]
# Ta tři čísla se můžou hodně lišit. Když dolar vůči koruně zlevní, je korunový výnos nižší než dolarový,
# a naopak. Inflace pak ubere další část.

# %%
# Vývoj hodnoty 100 vložených na začátku, v každé jednotce.
growth = pd.DataFrame({
    "USD": months.price_usd / first.price_usd * 100,
    "CZK": months.price_czk / first.price_czk * 100,
    "CZK po inflaci": (months.price_czk / first.price_czk) / (months.cpi / first.cpi) * 100,
})
growth.index = pd.to_datetime(months.month)

fig, ax = plt.subplots(figsize=(9, 4.6))
for column, color in zip(growth.columns, [GREY, BLUE, ORANGE]):
    ax.plot(growth.index, growth[column], color=color, lw=2.2)
    ax.annotate(f" {column}: {growth[column].iloc[-1]:.0f}", (growth.index[-1], growth[column].iloc[-1]),
                va="center", color=INK, fontsize=9)
ax.set_xlim(growth.index[0], growth.index[-1] + pd.DateOffset(months=20))
ax.set_ylabel(f"Hodnota 100 vložených v {first.month}")
ax.set_title("Jeden fond, tři odpovědi")
fig.tight_layout()
fig.savefig("img/growth.png", dpi=160)
plt.show()

# %% [markdown]
# ## 2. Kolik z toho dělá kurz?
#
# Korunový výnos je dolarový výnos spojený se změnou kurzu:
#
# `(1 + výnos v CZK) = (1 + výnos v USD) × (1 + změna kurzu USD/CZK)`

# %%
fx = periods[["od", "kurz na začátku"]].copy()
fx["kurz na konci"] = last.usd_czk
fx["změna dolaru"] = fx["kurz na konci"] / fx["kurz na začátku"] - 1
fx.style.format({"kurz na začátku": "{:.2f}", "kurz na konci": "{:.2f}", "změna dolaru": pct})

# %%
fig, ax = plt.subplots(figsize=(9, 3.4))
ax.plot(growth.index, months.usd_czk, color=BLUE, lw=2)
ax.set_ylabel("Korun za 1 americký dolar")
ax.set_title(f"Dolar se pohyboval mezi {months.usd_czk.min():.0f} a {months.usd_czk.max():.0f} korunami")
fig.tight_layout()
fig.savefig("img/usd_czk.png", dpi=160)
plt.show()
print(f"nejníž {months.usd_czk.min():.2f}, nejvýš {months.usd_czk.max():.2f}")

# %% [markdown]
# ## 3. Pravidelné investování: stejná částka každý měsíc
#
# Neinvestuju jednu velkou částku. Posílám peníze postupně, takže každý vklad nakupuje za jinou cenu
# a jiný kurz a každý je investovaný jinak dlouho.
#
# Simulace je obyčejný cyklus přes měsíce:
#
# - každý měsíc koupím `částka / cena v CZK` kusů fondu,
# - na konci je hodnota `počet kusů × poslední cena`,
# - kvůli inflaci přepočtu každý vklad na dnešní koruny: `částka × CPI dnes / CPI tehdy`.

# %%
MONTHLY_AMOUNT = 10_000   # korun měsíčně


def invest_monthly(table, amount, n_months):
    """Investuje `amount` korun na konci každého z posledních `n_months` měsíců tabulky."""
    today = table.iloc[-1]
    units = 0.0             # kolik kusů fondu mám
    paid = 0.0              # kolik korun jsem poslal
    paid_today = 0.0        # tytéž vklady v dnešních korunách
    history = []

    for row in table.tail(n_months).itertuples():
        units += amount / row.price_czk
        paid += amount
        paid_today += amount * today.cpi / row.cpi
        history.append({"month": row.month, "paid": paid, "value": units * row.price_czk})

    value = units * today.price_czk
    return {
        "měsíců": n_months,
        "vloženo": paid,
        "hodnota": value,
        "zisk": value - paid,
        "zisk %": value / paid - 1,
        "vloženo v dnešních korunách": paid_today,
        "zisk po inflaci": value - paid_today,
        "zisk po inflaci %": value / paid_today - 1,
    }, pd.DataFrame(history)


results = []
for n_months in [12, 24, 60, len(months)]:
    summary, _ = invest_monthly(months, MONTHLY_AMOUNT, n_months)
    results.append(summary)

plan = pd.DataFrame(results).set_index("měsíců")
plan.style.format({
    "vloženo": kc, "hodnota": kc, "zisk": lambda v: kc(v, True), "zisk %": pct,
    "vloženo v dnešních korunách": kc, "zisk po inflaci": lambda v: kc(v, True), "zisk po inflaci %": pct,
})

# %%
two_years, history = invest_monthly(months, MONTHLY_AMOUNT, 24)
history.index = pd.to_datetime(history.month)

fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(history.index, history.paid, color=GREY, lw=2.2)
ax.plot(history.index, history.value, color=BLUE, lw=2.2)
ax.annotate(f" vloženo: {kc(two_years['vloženo'])}", (history.index[-1], history.paid.iloc[-1]), va="center", fontsize=9)
ax.annotate(f" hodnota: {kc(two_years['hodnota'])}", (history.index[-1], history.value.iloc[-1]), va="center", fontsize=9)
ax.set_xlim(history.index[0], history.index[-1] + pd.DateOffset(months=6))
ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}".replace(",", " "))
ax.set_title(f"{kc(MONTHLY_AMOUNT)} měsíčně za posledních 24 měsíců")
fig.tight_layout()
fig.savefig("img/monthly_24.png", dpi=160)
plt.show()

print(f"Vloženo:         {kc(two_years['vloženo']):>12}")
print(f"Hodnota:         {kc(two_years['hodnota']):>12}")
print(f"Zisk:            {kc(two_years['zisk'], True):>12}  ({pct(two_years['zisk %'])})")
print(f"Zisk po inflaci: {kc(two_years['zisk po inflaci'], True):>12}  ({pct(two_years['zisk po inflaci %'])})")

# %% [markdown]
# ## 4. Byly poslední dva roky typické?
#
# Dva dobré roky říkají málo o dalších dvou. Abych viděl rozpětí, zopakuju stejný dvouletý plán
# pro každý možný začátek v datech a podívám se, jak který dopadl.

# %%
outcomes = []
for end in range(24, len(months) + 1):
    window = months.iloc[:end]                    # tvářím se, že data končí tady
    summary, _ = invest_monthly(window, MONTHLY_AMOUNT, 24)
    outcomes.append({"end": window.iloc[-1].month, "real": summary["zisk po inflaci %"]})
outcomes = pd.DataFrame(outcomes)

real = outcomes["real"]
print(f"{len(outcomes)} dvouletých období")
print(f"po inflaci ve ztrátě skončilo: {(real < 0).mean() * 100:.0f} %")
print(f"nejhorší {pct(real.min())}   medián {pct(real.median())}   nejlepší {pct(real.max())}")
print(f"to poslední: {pct(real.iloc[-1])}")

# %%
fig, ax = plt.subplots(figsize=(9, 3.6))
ends = pd.to_datetime(outcomes.end)
ax.bar(ends, real * 100, width=25, color=[ORANGE if v < 0 else BLUE for v in real])
ax.axhline(0, color=INK, lw=0.8)
ax.yaxis.set_major_formatter(lambda v, _: f"{v:+.0f} %")
ax.set_xlabel("Měsíc, ve kterém dvouletý plán skončil")
ax.set_title(f"Zisk po inflaci u každého dvouletého plánu od roku {first.month[:4]}")
fig.tight_layout()
fig.savefig("img/two_year_plans.png", dpi=160)
plt.show()

# %% [markdown]
# ## 5. Vlastní nákupy
#
# Ve skutečnosti nikdo neinvestuje přesně na konci každého měsíce. Některý měsíc vynechám, jindy pošlu víc.
# Proto jde stejný výpočet pustit nad seznamem skutečných nákupů: datum a částka v korunách.
#
# Rozdíly proti části 3:
#
# - používají se **denní** ceny a kurzy, takže každý nákup se ocení cenou ze svého dne
#   (připadne-li na víkend nebo svátek, vezme se nejbližší další obchodní den),
# - hodnota se počítá k poslednímu dni, pro který jsou data,
# - inflace za poslední měsíce, kde ještě není zveřejněná, se bere z posledního známého měsíce.
#
# Soubor `purchases.example.csv` je vymyšlený příklad: 13 nákupů po 10 000 Kč během 18 měsíců.
# Vlastní nákupy si uložím do `my_purchases.csv`, který se do repozitáře nenahrává, a spustím
# `python purchases.py my_purchases.csv`.
#
# Na vlastním účtu jsem to ověřil: hodnota spočítaná jen z veřejných dat a seznamu nákupů se od stavu,
# který ukazoval broker, lišila o méně než 0,1 %.

# %%
days = load_days()
example = load_purchases("purchases.example.csv")
result = evaluate_purchases(days, example)

print(f"Nákupů:               {result['purchases']}")
print(f"Vloženo:              {kc(result['paid']):>12}")
print(f"Hodnota k {result['as_of']}: {kc(result['value']):>12}")
print(f"Zisk:                 {kc(result['profit'], True):>12}  ({pct(result['profit_pct'])})")
print(f"Zisk po inflaci:      {kc(result['profit_real'], True):>12}  ({pct(result['profit_real_pct'])})")

# %% [markdown]
# ## Co v tom není
#
# - **Poplatky brokera a poplatky za směnu měn.** Liší se podle brokera.
# - **Daně.** Nepočítám je.
# - **Skutečný kurz směny.** Používám kurz ČNB, broker směňuje za svůj.
# - **Národní index inflace.** Používám harmonizovaný index Eurostatu (HICP). Index ČSÚ se mírně liší.
# - **Budoucnost.** Data pokrývají jen roky od vzniku fondu v roce 2019, což bylo pro americké akcie neobvykle dobré období.
#
# Je to analýza minulých dat, ne investiční doporučení.
