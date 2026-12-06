"""Spec (KPIs, charts, findings) for the UK house prices dashboard, deck and README.

Every figure is computed here from the two raw files in ../data:
  nationwide_uk_house_prices.csv  Nationwide HPI, quarterly average price 1953 Q1 - 2026 Q3
  worldbank_uk_inflation.csv      World Bank annual UK consumer-price inflation (%), 1960-2025
"""
from pathlib import Path
import pandas as pd, numpy as np
from helpers import *

D = Path(__file__).resolve().parent.parent / "data"


def load():
    d = pd.read_csv(D / "nationwide_uk_house_prices.csv", parse_dates=["Date"])
    d.columns = ["date", "all", "ch_all", "new", "ch_new", "modern", "ch_modern", "older", "ch_older"]
    d["q"] = d.date.dt.year.astype(str) + " Q" + ((d.date.dt.month - 1) // 3 + 1).astype(str)
    inf = pd.read_csv(D / "worldbank_uk_inflation.csv")
    inf = inf[inf["Country Code"] == "GBR"].set_index("Year")["CPI"].sort_index()
    # Chain annual inflation rates into a price level, rebased so 2025 = 1
    lvl = (1 + inf / 100).cumprod()
    lvl = lvl / lvl.loc[inf.index.max()]
    return d, inf, lvl


def episodes(x, min_depth):
    """Peak-to-trough falls of at least min_depth (negative fraction) in series x."""
    out, peak_i, trough_i = [], x.index[0], None
    for i, v in x.items():
        if v >= x[peak_i]:
            if trough_i is not None:
                depth = x[trough_i] / x[peak_i] - 1
                if depth <= min_depth:
                    out.append((peak_i, trough_i, i, depth))
            peak_i, trough_i = i, None
        elif trough_i is None or v < x[trough_i]:
            trough_i = i
    if trough_i is not None:
        depth = x[trough_i] / x[peak_i] - 1
        if depth <= min_depth:
            out.append((peak_i, trough_i, None, depth))
    return out


def cagr(a, b, years):
    return ((b / a) ** (1 / years) - 1) * 100


def housing():
    d, inf, lvl = load()
    x = d.set_index("date")["all"]
    qlab = dict(zip(d.date, d.q))
    last = d.iloc[-1]
    ann = d.groupby(d.date.dt.year)["all"].mean()              # annual average price
    full_years = ann.index[ann.index < last.date.year]          # last year is partial
    real = (ann.loc[lvl.index] / lvl).dropna()                  # 2025 £
    growth = ann.loc[full_years].pct_change() * 100             # calendar-year growth of annual average

    # Downturns, nominal quarterly (>=5%) and real annual (>=10%)
    nom_eps = episodes(x, -0.05)
    real_eps = episodes(real, -0.10)

    def q_between(a, b):
        return round((b.year - a.year) * 4 + (b.month - a.month) / 3)

    nom_rows = [[f"{qlab[p]}", f"{qlab[t]}", dep * 100, x[p], x[t],
                 (q_between(p, r) / 4 if r is not None else float("nan"))] for p, t, r, dep in nom_eps]
    real_rows = [[str(p), str(t), dep * 100, real[p], real[t], (r - p if r is not None else float("nan"))]
                 for p, t, r, dep in real_eps]

    # New-build premium over the all-homes average
    prem = (d["new"] / d["all"] - 1) * 100

    # Decades
    dec_rows = []
    for s in range(1960, 2030, 10):
        e = min(s + 10, 2025)
        if e <= s:
            continue
        nom = cagr(ann[s], ann[e], e - s)
        cpi = cagr(lvl[s], lvl[e], e - s)
        rl = cagr(real[s], real[e], e - s)
        dec_rows.append([f"{s}–{e}", ann[s], ann[e], nom, cpi, rl])
    dec = pd.DataFrame(dec_rows, columns=["Period", "Start", "End", "Nominal", "CPI", "Real"])

    views = {}
    windows = [("1953–2026 (full history)", 1953), ("Since 2000", 2000), ("Last 10 years", last.date.year - 10)]
    for key, y0 in windows:
        dv = d[d.date.dt.year >= y0]
        first = dv.iloc[0]
        yrs = (last.date - first.date).days / 365.25
        mult = last["all"] / first["all"]
        g = growth[growth.index >= max(y0, 1954)].dropna()
        rv = real[real.index >= max(y0, 1960)]
        pv = prem[d.date.dt.year >= y0]
        worst_q = dv.loc[dv.ch_all.idxmin()]
        eps_in = [r for r, e in zip(nom_rows, nom_eps) if e[0].year >= y0 or (e[2] is None or e[2].year >= y0)]
        r_in = [r for r in real_rows if int(r[0]) >= y0 or int(r[1]) >= y0]
        dec_in = dec[dec.Period.str[:4].astype(int) + 10 > y0]
        kpis = [
            ["Average price", money(last["all"]), f"{last.q}, all UK homes"],
            [f"Change since {first.q[:4]}", f"×{mult:,.0f}" if mult >= 10 else f"+{(mult - 1) * 100:.0f}%",
             f"{cagr(first['all'], last['all'], yrs):.1f}% a year from {money(first['all'])}"],
            ["Real change", f"{(rv.iloc[-1] / rv.iloc[0] - 1) * 100:+.0f}%",
             f"{rv.index[0]}–{rv.index[-1]}, in 2025 £"],
            ["Latest annual growth", f"{last.ch_all:+.1f}%", f"Year to {last.q}; worst {worst_q.ch_all:+.1f}% in {worst_q.q}"],
        ]
        charts = [
            ch("line", "Average UK house price", "Nationwide, quarterly, all homes", list(dv.q), [S("Average price", dv["all"])],
               fmt="gbp", span=2),
            ch("bar", "Annual price growth", "Change in the calendar-year average price", list(g.index), [S("Growth", g.values,
               colors=[0 if v >= 0 else 7 for v in g.values])], fmt="pct", suffix=""),
            ch("line", "Nominal vs real price", "Annual average; real = 2025 £ using World Bank UK inflation",
               list(rv.index), [S("Nominal", ann.loc[rv.index].values), S("Real (2025 £)", rv.values)], fmt="gbp"),
            ch("line", "New-build premium", "New-home price vs all-homes average", list(dv.q), [S("Premium", pv.values)],
               fmt="pct", zero=False),
            table("Growth by decade", "Annual averages; compound growth per year", ["Period", "Start price", "End price",
                  "Nominal % a yr", "Inflation % a yr", "Real % a yr"], dec_in.values.tolist(),
                  colfmt=["text", "gbpf", "gbpf", "dec1", "dec1", "dec1"]),
            table("Price falls: peak to trough", "Nominal falls of 5%+ (quarterly) · recovery = quarters back to the old peak, in years",
                  ["Peak", "Trough", "Fall %", "Peak price", "Trough price", "Years to recover"], eps_in,
                  colfmt=["text", "text", "dec1", "gbpf", "gbpf", "dec1"]),
            table("Real-terms falls", "Inflation-adjusted falls of 10%+ (annual, 2025 £) · years until the real peak was regained; – = not yet regained",
                  ["Peak", "Trough", "Fall %", "Peak (2025 £)", "Trough (2025 £)", "Years to recover"], r_in,
                  colfmt=["text", "text", "dec1", "gbpf", "gbpf", "int"]),
        ]
        views[key] = {"kpis": kpis, "charts": charts}

    # ---- findings (full history)
    f0 = d.iloc[0]
    yrs_all = (last.date - f0.date).days / 365.25
    big = min(nom_eps, key=lambda e: e[3])
    gfc = [e for e in nom_eps if e[0].year == 2007][0]
    bigr = min(real_eps, key=lambda e: e[3])
    best_dec = dec.loc[dec.Real.idxmax()]
    worst_dec = dec.loc[dec.Real.idxmin()]
    peak22 = [e for e in nom_eps if e[0].year == 2022]
    rlast = real_eps[-1]
    insights = [
        f"The average UK home cost {money(f0['all'])} in {f0.q} and {money(last['all'])} in {last.q}: ×{last['all'] / f0['all']:.0f} in {yrs_all:.0f} years, or {cagr(f0['all'], last['all'], yrs_all):.1f}% a year.",
        f"After inflation the rise is far smaller: real prices grew {(real.iloc[-1] / real.iloc[0] - 1) * 100:.0f}% from 1960 to 2025 ({cagr(real.iloc[0], real.iloc[-1], 65):.1f}% a year in 2025 £).",
        f"The deepest nominal fall was {-big[3] * 100:.1f}% ({qlab[big[0]]} to {qlab[big[1]]}) and prices took {q_between(big[0], big[2]) / 4:.1f} years to regain the peak; the 2007–09 crash cut {-gfc[3] * 100:.1f}% and took {q_between(gfc[0], gfc[2]) / 4:.1f} years.",
        f"In real terms the worst slump was {-bigr[3] * 100:.0f}% ({bigr[0]}–{bigr[1]}) and took {bigr[2] - bigr[0]} years to recover; the {real_eps[0][0]}–{str(real_eps[0][1])[2:]} real fall of {-real_eps[0][3] * 100:.0f}% never shows in nominal prices because inflation ran so high.",
        f"{best_dec.Period} was the best decade for real growth ({best_dec.Real:.1f}% a year); {worst_dec.Period} was the worst ({worst_dec.Real:+.1f}% a year).",
        (f"Nominal prices fell {-peak22[0][3] * 100:.1f}% after the {qlab[peak22[0][0]]} peak and were back above it by {qlab[peak22[0][2]]}, but in real terms {rlast[1]} prices were still {-rlast[3] * 100:.0f}% below the {rlast[0]} peak."
         if peak22 and peak22[0][2] is not None and rlast[2] is None else f"Annual growth has slowed to {last.ch_all:+.1f}% in {last.q}."),
    ]
    return {
        "slug": "uk-house-prices-analysis", "title": "UK House Prices 1953–2026", "eyebrow": "Housing market · Economics",
        "lede": f"73 years of Nationwide's quarterly UK house price index ({d.iloc[0].q} to {last.q}), with inflation-adjusted prices, decade growth rates, crashes and recoveries, and the new-build premium.",
        "source": "Nationwide HPI via datasets/house-prices-uk (PDDL) + World Bank UK inflation via datasets/cpi (PDDL); retrieved 6 Dec 2026",
        "footnote": "Nationwide methodology changed in 1960, 1974, 1983 and 1993; long-run comparisons are approximate.",
        "filterLabel": "Period", "views": views, "insights": insights,
        "method": [
            f"{len(d)} quarterly observations ({d.iloc[0].q} to {last.q}); Nationwide's published annual change matches pct_change(4) to within {(x.pct_change(4) * 100 - d.set_index('date').ch_all).abs().max():.2f} points.",
            "Real prices: World Bank annual UK inflation (FP.CPI.TOTL.ZG, 1960–2025) chained into a price index rebased to 2025, then applied to each year's average price.",
            "Downturns found by tracking the running peak: a fall is the lowest point before the series regains that peak.",
            f"Annual growth uses calendar-year averages; {last.date.year} has only {int((d.date.dt.year == last.date.year).sum())} quarters, so it is left out of yearly and decade figures.",
            "Nationwide's modern and older property sub-series stop in 2015, so the property-type view uses new homes vs the all-homes average.",
            "Sources: github.com/datasets/house-prices-uk (Nationwide HPI, ODC-PDDL 1.0) and github.com/datasets/cpi (World Bank FP.CPI.TOTL.ZG, ODC-PDDL 1.0), both retrieved 6 Dec 2026.",
        ],
        "deck": {"headline": f"Since 1960 house prices rose ×{ann[2025] / ann[1960]:.0f}, but only ×{real[2025] / real[1960]:.1f} after inflation"},
        "_d": d, "_real": real, "_ann": ann, "_growth": growth, "_dec": dec, "_nom": nom_rows, "_realrows": real_rows, "_prem": prem,
    }
