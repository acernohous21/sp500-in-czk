# Kolik S&P 500 doopravdy vydělal českému investorovi?

Každý graf S&P 500 je v amerických dolarech. Český investor kupuje za koruny a v korunách utrácí,
takže mezi grafem a peněženkou stojí dvě věci: **kurz** a **inflace**.

Projekt spojuje tři veřejné zdroje dat a odpovídá na jednu otázku:
**kolik fond na S&P 500 vydělal v korunách po inflaci?**

Celá analýza i s kódem je v [analysis.ipynb](analysis.ipynb).

## Co vyšlo

Data od května 2019, kdy fond vznikl, do října 2026 (90 měsíců).

### Jeden fond, tři odpovědi

| Období | USD | CZK | CZK po inflaci |
| --- | --- | --- | --- |
| Poslední rok | +12,1 % | +16,1 % | +13,7 % |
| Poslední 2 roky | +35,3 % | +26,8 % | +21,4 % |
| Posledních 5 let | +75,1 % | +73,1 % | +27,3 % |
| Od května 2019 | +191,4 % | +174,5 % | +85,8 % |

- **Za posledních pět let sebrala většinu zisku inflace.** Fond vynesl 11,6 % ročně v korunách,
  ale po české inflaci jen 4,9 % ročně.
- **Kurz funguje oběma směry.** Za poslední rok dolar vůči koruně posílil o 3,6 %, což pomohlo.
  Za poslední dva roky oslabil o 6,3 % a českého investora to stálo asi čtvrtinu dolarového výnosu.

![Vývoj hodnoty 100 ve třech jednotkách](img/growth.png)

### Pravidelně 10 000 Kč měsíčně

| Měsíců | Vloženo | Hodnota | Zisk | Zisk po inflaci |
| --- | --- | --- | --- | --- |
| 12 | 120 000 Kč | 132 159 Kč | +12 159 Kč (+10,1 %) | +10 722 Kč (+8,8 %) |
| 24 | 240 000 Kč | 280 157 Kč | +40 157 Kč (+16,7 %) | +35 310 Kč (+14,4 %) |
| 60 | 600 000 Kč | 887 178 Kč | +287 178 Kč (+47,9 %) | +235 933 Kč (+36,2 %) |

### Dva dobré roky nejsou pravidlo

Když stejný dvouletý plán zopakuju pro každý možný začátek v datech, vyjde 67 dvouletých období.
**27 % z nich skončilo po inflaci ve ztrátě.** Nejhorší ztratilo 19,6 %, medián je +9,7 %, nejlepší vydělalo 34,1 %.

![Každý dvouletý plán](img/two_year_plans.png)

## Vlastní nákupy

Stejný výpočet jde pustit nad seznamem skutečných nákupů. Stačí CSV se dvěma sloupci:

```
date,amount_czk
2025-06-16,10000
2025-08-04,15000
```

```bash
python purchases.py my_purchases.csv
```

Každý nákup se ocení cenou fondu a kurzem ze svého dne. Soubor `my_purchases.csv` je v `.gitignore`,
takže zůstane jen v počítači. Ukázka formátu je v `purchases.example.csv`.

Výpočet jsem ověřil na vlastním účtu: hodnota spočítaná jen z veřejných dat a seznamu nákupů se od stavu,
který ukazoval broker, lišila o méně než 0,1 %.

## Data

| Data | Zdroj |
| --- | --- |
| Denní cena Vanguard S&P 500 UCITS ETF (VUAA, USD, akumulační), londýnská burza | Yahoo Finance, rozhraní pro grafy |
| Denní kurz USD/CZK | [Česká národní banka](https://www.cnb.cz/cs/financni-trhy/devizovy-trh/kurzy-devizoveho-trhu/kurzy-devizoveho-trhu/) |
| České spotřebitelské ceny, HICP, 2015 = 100 | [Eurostat, prc_hicp_minr](https://ec.europa.eu/eurostat/databrowser/view/prc_hicp_minr/default/table) |

Používám cenu fondu, který sám držím, ne index. V jeho ceně jsou už reinvestované dividendy i poplatek fondu.
Pro každý měsíc beru cenu a kurz z posledního obchodního dne.

## Co v tom není

- Poplatky brokera a poplatky za směnu měn.
- Daně.
- Skutečný kurz směny: počítám s kurzem ČNB, broker směňuje za svůj.
- Národní index inflace: harmonizovaný index Eurostatu se od čísla ČSÚ mírně liší.
- Budoucnost: data pokrývají jen roky od 2019, pro americké akcie neobvykle dobré období.

Je to analýza minulých dat, ne investiční doporučení.

## Spuštění

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows; na Linuxu a macOS: source .venv/bin/activate
pip install -r requirements.txt

python fetch.py                   # stáhne data do data/raw (s --refresh je stáhne znovu)
jupyter notebook analysis.ipynb
```

## Soubory

```
fetch.py                 stažení tří zdrojů dat
data.py                  načtení a spojení do tabulky po měsících a po dnech
purchases.py             výpočet nad seznamem vlastních nákupů
analysis.ipynb           analýza s grafy
analysis.py              tentýž notebook jako čistý text, kvůli čitelným změnám v gitu
purchases.example.csv    ukázka formátu nákupů
```
