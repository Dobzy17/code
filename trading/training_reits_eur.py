"""Autres marchés : immobilier coté (iShares Developed Markets Property Yield, IWDP, en euros) dans un cœur Monde CW8, 2010+.
Diversifie-t-il, ou est-ce déjà dans l'ETF Monde ? Frais 0,20 %.
Usage : python3 trading/training_reits_eur.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd

import backtest as bt
from data import load_prices

P = 252


def main():
    tick = None
    for t in ("IWDP.AS", "IWDP.L", "IPRP.AS"):
        try:
            s = load_prices([t], start="2009-01-01")[t].dropna()
            if len(s) > 2000:
                tick = t
                break
        except Exception:
            continue
    p = load_prices(["CW8.PA", tick], start="2009-01-01").ffill().loc["2010-01-01":].dropna()
    md = [f"# Immobilier coté ({tick}) dans un cœur Monde (CW8), en euros", "", f"{p.index[0].date()} → {p.index[-1].date()}.", "",
          "| Part d'immobilier | 2010-2017 | 2018+ | Perte max | Sharpe 2018+ |", "|---|---|---|---|---|"]
    for x in (0.0, 0.10, 0.20, 1.0):
        w = pd.DataFrame({"CW8.PA": 1 - x, tick: x}, index=p.index)
        eq = bt.run(p, w)
        a, b = eq["2010":"2017"], eq["2018":]
        ma, mb, mf = bt.metrics(a / a.iloc[0], P), bt.metrics(b / b.iloc[0], P), bt.metrics(eq / eq.iloc[0], P)
        md.append(f"| {x:.0%} | {ma['rendement_annuel']:+.1%} | {mb['rendement_annuel']:+.1%} | {mf['perte_max']:.0%} | {mb['sharpe']:.2f} |")
    c = p.pct_change().dropna().corr().iloc[0, 1]
    md.append(f"\nCorrélation quotidienne immobilier / Monde : {c:+.2f}.")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_reits_eur_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
