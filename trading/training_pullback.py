"""Radar (piste Quantpedia « multi-asset pullback ») : sur 6 ETF, acheter après 5 jours de baisse cumulée SI l'actif est au-dessus de sa moyenne
200 séances, garder 5 jours. Comparé à « tenir quand au-dessus de la moyenne 200 » et à l'achat-conservation à poids égaux. Frais 0,20 %.
Usage : python3 trading/training_pullback.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd

import backtest as bt
from data import load_prices

P = 252
ETF = ["SPY", "VGK", "EEM", "IEF", "GLD", "DBC"]


def main():
    p = load_prices(ETF, start="2006-01-01").dropna()
    up = p > p.rolling(200).mean()
    dip = p / p.shift(5) - 1 < 0
    entry = up & dip
    hold = entry.astype(float).rolling(5, min_periods=1).max()          # garder 5 jours après un signal
    n = len(ETF)
    variants = {"Achat-conservation, poids égaux": pd.DataFrame(1 / n, index=p.index, columns=ETF),
                "Tendance (au-dessus de la moyenne 200 j)": up.astype(float) / n,
                "Replis dans la tendance (5 j de baisse, garder 5 j)": hold / n}
    md = ["# Acheter les replis dans une tendance haussière (6 ETF multi-actifs)", "",
          "| Variante | 2007-2015 | 2016+ | Perte max | Sharpe 2016+ | Temps investi | Ordres |", "|---|---|---|---|---|---|---|"]
    for name, w in variants.items():
        eq = bt.run(p, w)
        x, y = eq["2007":"2015"], eq["2016":]
        mx, my, mf = bt.metrics(x / x.iloc[0], P), bt.metrics(y / y.iloc[0], P), bt.metrics(eq["2007":] / eq["2007":].iloc[0], P)
        md.append(f"| {name} | {mx['rendement_annuel']:+.1%} | {my['rendement_annuel']:+.1%} | {mf['perte_max']:.0%} | {my['sharpe']:.2f} | "
                  f"{w.sum(axis=1).mean():.0%} | {int((w.diff().abs() > 1e-9).sum().sum())} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_pullback_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
