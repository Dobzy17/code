"""Hors marché : (1) l'écart de taux États-Unis − zone euro annonce-t-il l'euro/dollar ? (2) Combien le change pèse-t-il
sur un portefeuille en dollars pour un investisseur en euros ? Taux OCDE à 3 mois (FRED, mensuels, connus le mois suivant).
Usage : python3 trading/training_eurusd.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd

import backtest as bt
from data import load_prices
from training_curve import fred


def main():
    fx = load_prices(["EURUSD=X"], start="2003-01-01")["EURUSD=X"].dropna()
    fxm = fx.resample("ME").last()
    diff = (fred("IR3TIB01USM156N") - fred("IR3TIB01EZM156N")).resample("ME").last().shift(1)   # connu le mois suivant
    d = pd.DataFrame({"chg_diff_6m": diff - diff.shift(6), "fx_fwd_3m": fxm.shift(-3) / fxm - 1}).dropna()
    q = pd.qcut(d.chg_diff_6m, 3, labels=["écart qui se resserre (taux US baissent vs euro)", "stable", "écart qui s'élargit (taux US montent vs euro)"])
    md = ["# Taux et euro/dollar", "", "## 1. Variation sur 6 mois de l'écart de taux US − zone euro, puis euro/dollar sur 3 mois", "",
          "| Situation | Mois | Euro/dollar +3 mois (moyenne) | % de hausse de l'euro |", "|---|---|---|---|"]
    for g in q.cat.categories:
        x = d.fx_fwd_3m[q == g]
        md.append(f"| {g} | {len(x)} | {x.mean():+.2%} | {(x > 0).mean():.0%} |")
    md.append(f"\nCorrélation : {d.chg_diff_6m.corr(d.fx_fwd_3m):+.2f} (avant 2015 : {d[:'2014'].chg_diff_6m.corr(d[:'2014'].fx_fwd_3m):+.2f} ; "
              f"depuis 2015 : {d['2015':].chg_diff_6m.corr(d['2015':].fx_fwd_3m):+.2f}).")
    acwi = load_prices(["ACWI"], start="2008-01-01")["ACWI"].dropna()
    eur = (acwi / fx.reindex(acwi.index).ffill()).dropna()
    m_usd, m_eur = bt.metrics(acwi / acwi.iloc[0], 252), bt.metrics(eur / eur.iloc[0], 252)
    md += ["", "## 2. ETF monde en dollars, vu en euros (2008 → aujourd'hui)", "",
           f"- En dollars : {m_usd['rendement_annuel']:+.1%}/an, perte max {m_usd['perte_max']:.0%}.",
           f"- En euros : {m_eur['rendement_annuel']:+.1%}/an, perte max {m_eur['perte_max']:.0%}.",
           f"- Euro/dollar : {fx.loc[acwi.index[0]:].iloc[0]:.3f} → {fx.iloc[-1]:.3f}. Corrélation quotidienne dollar (inverse de l'euro) / actions : "
           f"{(-fx.pct_change()).reindex(acwi.index).corr(acwi.pct_change()):+.2f}."]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_eurusd_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
