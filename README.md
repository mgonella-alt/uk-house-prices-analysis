# UK House Prices 1953–2026

*Housing market · Economics*

73 years of Nationwide's quarterly UK house price index (1953 Q1 to 2026 Q3), with inflation-adjusted prices, decade growth rates, crashes and recoveries, and the new-build premium.

**[Open the interactive dashboard](https://mgonella-alt.github.io/uk-house-prices-analysis/)** · [Findings deck (PDF)](deck/uk-house-prices-analysis-findings.pdf) · [PowerPoint](deck/uk-house-prices-analysis-findings.pptx)

![Dashboard screenshot](images/dashboard.png)

## My approach

I wanted to separate the headline price rise from the real one, so annual inflation is chained into a price index and applied to every year. Each crash is measured from the previous peak, which gives one consistent rule for how deep it was and how long recovery took.

*Built with AI assistance (Claude). Figures checked against the source data.*

## At a glance

| Average price | Change since 1953 | Real change | Latest annual growth |
|---|---|---|---|
| **£276.2k** | **×146** | **+393%** | **+1.2%** |

## Key findings

- The average UK home cost £1.9k in 1953 Q1 and £276.2k in 2026 Q3: ×146 in 73 years, or 7.0% a year.
- After inflation the rise is far smaller: real prices grew 393% from 1960 to 2025 (2.5% a year in 2025 £).
- The deepest nominal fall was 20.2% (1989 Q3 to 1993 Q1) and prices took 8.5 years to regain the peak; the 2007–09 crash cut 18.7% and took 6.8 years.
- In real terms the worst slump was 36% (1989–1995) and took 13 years to recover; the 1973–77 real fall of 27% never shows in nominal prices because inflation ran so high.
- 2000–2010 was the best decade for real growth (5.3% a year); 2020–2025 was the worst (-0.7% a year).
- Nominal prices fell 5.5% after the 2022 Q3 peak and were back above it by 2026 Q1, but in real terms 2025 prices were still 11% below the 2022 peak.

## Data & method

- 295 quarterly observations (1953 Q1 to 2026 Q3); Nationwide's published annual change matches pct_change(4) to within 0.07 points.
- Real prices: World Bank annual UK inflation (FP.CPI.TOTL.ZG, 1960–2025) chained into a price index rebased to 2025, then applied to each year's average price.
- Downturns found by tracking the running peak: a fall is the lowest point before the series regains that peak.
- Annual growth uses calendar-year averages; 2026 has only 3 quarters, so it is left out of yearly and decade figures.
- Nationwide's modern and older property sub-series stop in 2015, so the property-type view uses new homes vs the all-homes average.

**Sources** (both retrieved 6 Dec 2026):

- Nationwide House Price Index, quarterly UK average price 1953 Q1 – 2026 Q3, via [datasets/house-prices-uk](https://github.com/datasets/house-prices-uk) (original: [Nationwide](https://www.nationwidehousepriceindex.co.uk/download/uk-house-prices-since-1952)). Data package licence: [ODC-PDDL 1.0](http://opendatacommons.org/licenses/pddl/1.0/). File: `data/nationwide_uk_house_prices.csv`.
- World Bank annual UK consumer-price inflation (indicator FP.CPI.TOTL.ZG), 1960–2025, via [datasets/cpi](https://github.com/datasets/cpi). Data package licence: [ODC-PDDL 1.0](http://opendatacommons.org/licenses/pddl/1.0/). File: `data/worldbank_uk_inflation.csv` (the United Kingdom rows only).
- Nationwide's methodology changed in 1960, 1974, 1983 and 1993, so very long-run comparisons are approximate.

## Dashboard features

- KPI cards, 4 charts and 3 tables, with a **period filter** (full history, since 2000, last 10 years) that recomputes everything
- Hover tooltips, a table view for every chart, light/dark mode
- Nominal and inflation-adjusted views side by side; crash and recovery tables built from a running-peak drawdown

## Repository contents

```
index.html                 interactive dashboard (self-contained, Chart.js)
data/                      raw data used
analysis/                  Python: metrics, findings and dashboard build
deck/                      findings deck (.pptx and .pdf)
images/dashboard.png       screenshot
```

## Reproduce

```bash
pip install -r analysis/requirements.txt
python analysis/build.py      # rebuilds index.html from data/ and prints the findings
```

## Tools

Python (pandas, NumPy) · Chart.js · PowerPoint (native, editable charts) · GitHub Pages

---
Michael Gonella · Data Analytics Portfolio
