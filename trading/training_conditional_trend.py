"""Autres marchés : appliquer la règle de tendance au S&P 500 SEULEMENT quand l'inflation connue dépasse 4 % (leçon 78),
sur 1950-2026 pour inclure les années 1970-1980. Cours SANS dividendes et cash SANS intérêt pour TOUTES les variantes
(comparaison équitable faute de données gratuites fiables avant 1993). Inflation FRED CPIAUCSL, connue ~6 semaines après le mois.
Usage : python3 trading/training_conditional_trend.py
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


def main():
    px = load_prices(["^GSPC"], start="1950-01-01")["^GSPC"].dropna()
    cpi = fred("CPIAUCSL")
    infl = cpi / cpi.shift(12) - 1
    infl.index = infl.index + pd.DateOffset(months=1, days=14)
    high = (infl.reindex(px.index, method="ffill") >= 0.04).astype(float)
    trend = st.trend_band(px.to_frame(), 150, 0.03)["^GSPC"]
    variants = {"Toujours investi": pd.Series(1.0, index=px.index),
                "Tendance tout le temps": trend,
                "Tendance seulement si inflation ≥ 4 %": high * trend + (1 - high) * 1.0}
    md = ["# Tendance conditionnelle à l'inflation, S&P 500 1951-2026 (cours seuls, cash à 0 %)", "",
          f"Jours d'inflation forte (connue) : {high.loc['1951':].mean():.0%}.", "",
          "| Variante | 1951-1969 | 1970-1989 | 1990-2009 | 2010-2026 | Perte max | Ordres |", "|---|---|---|---|---|---|---|"]
    for name, inv in variants.items():
        w = inv.to_frame("^GSPC")
        eq = bt.run(px.to_frame(), w)
        vals = []
        for a, b in (("1951", "1969"), ("1970", "1989"), ("1990", "2009"), ("2010", "2026")):
            x = eq[a:b]
            vals.append(bt.metrics(x / x.iloc[0], P)["rendement_annuel"])
        mf = bt.metrics(eq["1951":] / eq["1951":].iloc[0], P)
        n = int((inv.diff().abs() > 0).sum())
        md.append(f"| {name} | " + " | ".join(f"{v:+.1%}" for v in vals) + f" | {mf['perte_max']:.0%} | {n} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_conditional_trend_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
