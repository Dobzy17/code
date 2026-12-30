"""Autres marchés (piste Quantpedia 2025) : or si l'inflation connue ACCÉLÈRE (glissement sur 12 mois plus haut qu'il y a 3 mois), obligations
d'État (IEF) si elle ralentit, contre 50/50 sans règle et contre chacun seul. Rééquilibrage mensuel, frais 0,20 %, inflation connue ~6 semaines après le mois.
Usage : python3 trading/training_gold_bonds_inflation.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd

import backtest as bt
from data import load_prices
from training_curve import fred

P = 252


def main():
    cpi = fred("CPIAUCSL")
    yoy = cpi / cpi.shift(12) - 1
    accel = (yoy > yoy.shift(3))
    accel.index = accel.index + pd.DateOffset(months=1, days=14)
    p = load_prices(["GLD", "IEF"], start="2005-01-01").dropna()
    a = accel.reindex(p.index, method="ffill").fillna(False)
    ends = p.index.to_series().groupby(p.index.to_period("M")).max().values
    w = pd.DataFrame(float("nan"), index=p.index, columns=p.columns)
    for d in ends:
        w.loc[d] = [1.0, 0.0] if a.loc[d] else [0.0, 1.0]
    w = w.ffill().fillna(0.0)
    variants = {"50/50 or + obligations": pd.DataFrame(0.5, index=p.index, columns=p.columns),
                "Or seul": pd.DataFrame({"GLD": 1.0, "IEF": 0.0}, index=p.index),
                "Obligations seules": pd.DataFrame({"GLD": 0.0, "IEF": 1.0}, index=p.index),
                "Or si inflation accélère, sinon obligations": w}
    md = ["# Or ou obligations selon l'inflation", "", "| Variante | 2005-2015 | 2016+ | Perte max | Sharpe 2016+ |", "|---|---|---|---|---|"]
    for name, ww in variants.items():
        eq = bt.run(p, ww)
        x, y = eq[:"2015"], eq["2016":]
        mx, my, mf = bt.metrics(x / x.iloc[0], P), bt.metrics(y / y.iloc[0], P), bt.metrics(eq / eq.iloc[0], P)
        md.append(f"| {name} | {mx['rendement_annuel']:+.1%} | {my['rendement_annuel']:+.1%} | {mf['perte_max']:.0%} | {my['sharpe']:.2f} |")
    md.append(f"\nAujourd'hui : l'inflation connue {'ACCÉLÈRE (signal : or)' if a.iloc[-1] else 'ralentit (signal : obligations)'}.")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_gold_bonds_inflation_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
