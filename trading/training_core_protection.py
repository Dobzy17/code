"""Autres marchés — test décisif : protéger le cœur actions avec (A) la tendance seulement si inflation ≥ 4 % (leçon 81),
(B) la règle de Sahm (leçon 64), ou (A+B) les deux (sortie si l'une OU l'autre le demande).
1. S&P 500 1961-2026 (cours seuls ; cash rémunéré au taux des bons du Trésor : sans cela, les années 1970-1980 à 8-10 % de taux faussent tout).
2. ETF Monde en EUROS (CW8.PA, l'ETF du futur PEA) depuis 2010, dividendes inclus, cash à 0 % (prudent).
Usage : python3 trading/training_core_protection.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd

import backtest as bt
import strategies as st
from data import load_prices
from training_curve import fred

P = 252


def signals(px: pd.Series):
    cpi = fred("CPIAUCSL")
    infl = cpi / cpi.shift(12) - 1
    infl.index = infl.index + pd.DateOffset(months=1, days=14)
    sahm = fred("SAHMREALTIME")
    sahm.index = sahm.index + pd.Timedelta(days=35)
    high = (infl.reindex(px.index, method="ffill") >= 0.04).astype(float)
    trig = (sahm.reindex(px.index, method="ffill") >= 0.5).astype(float)
    trend = st.trend_band(px.to_frame(), 150, 0.03).iloc[:, 0]
    a = high * trend + (1 - high)
    b = 1 - trig
    return {"Toujours investi": pd.Series(1.0, index=px.index), "A : tendance si inflation ≥ 4 %": a,
            "B : règle de Sahm": b, "A + B": (a * b)}


def table(px: pd.Series, periods, title, rf: pd.Series | None = None):
    md = [f"## {title}", "", "| Variante | " + " | ".join(f"{a}-{b}" for a, b in periods) + " | Perte max | Ordres |",
          "|---" * (len(periods) + 3) + "|"]
    for name, inv in signals(px).items():
        eq = bt.run(px.to_frame(), inv.to_frame(px.name), cash_rate=rf, periods_per_year=P)
        vals = [bt.metrics(eq[a:b] / eq[a:b].iloc[0], P)["rendement_annuel"] for a, b in periods]
        f = eq[periods[0][0]:]
        md.append(f"| {name} | " + " | ".join(f"{v:+.1%}" for v in vals) + f" | {bt.metrics(f / f.iloc[0], P)['perte_max']:.0%} | "
                  f"{int((inv[periods[0][0]:].diff().abs() > 0).sum())} |")
    return md + [""]


def main():
    sp = load_prices(["^GSPC"], start="1950-01-01")["^GSPC"].dropna()
    cw8 = load_prices(["CW8.PA"], start="2009-01-01")["CW8.PA"].dropna()
    md = ["# Protection du cœur actions : tendance si inflation forte, règle de Sahm, ou les deux", ""]
    irx = load_prices(["^IRX"], start="1960-01-01")["^IRX"] / 100
    md += table(sp.loc["1961":], [("1961", "1969"), ("1970", "1989"), ("1990", "2009"), ("2010", "2026")],
                "1. S&P 500 1961-2026 (cours seuls, cash rémunéré au taux des bons du Trésor à 3 mois)", irx)
    md += table(cw8, [("2010", "2017"), ("2018", "2026")], "2. ETF Monde en euros (CW8, éligible PEA)")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_core_protection_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
