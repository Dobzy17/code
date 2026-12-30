"""Bourse : momentum sur les grandes actions américaines (12 mois sauf le dernier, 10 meilleures sur ~90, rééquilibrage mensuel).
BIAIS DU SURVIVANT : la liste est celle des géants d'AUJOURD'HUI (tous ont réussi). Pour le neutraliser en partie,
on compare le momentum au panier des MÊMES actions à poids égaux (même biais des deux côtés) ; l'écart entre les deux
est la seule mesure honnête ici. Frais 0,20 %.
Usage : python3 trading/training_momentum_stocks.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd

import backtest as bt
from data import clean_spikes, load_prices

P = 252
UNIVERSE = ("AAPL MSFT AMZN NVDA GOOGL META BRK-B TSLA JPM JNJ V UNH XOM PG MA HD CVX MRK ABBV PEP KO AVGO COST LLY WMT BAC "
            "PFE TMO CSCO MCD ABT CRM ACN DHR NKE LIN TXN VZ ADBE CMCSA NEE WFC PM ORCL BMY RTX UPS HON AMGN QCOM UNP T LOW "
            "SBUX IBM INTU CAT GS MS BA AMD SPGI GE BLK DE MDT ISRG GILD AMT CVS AXP MDLZ C ADP TJX MO SCHW CB MMM BKNG LMT "
            "USB DUK SO CL EMR COP F MET AIG").split()


def momentum(p: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    mom = p.shift(21) / p.shift(252) - 1
    ends = p.index.to_series().groupby(p.index.to_period("M")).max().values
    w = pd.DataFrame(float("nan"), index=p.index, columns=p.columns)
    for d in ends:
        m = mom.loc[d].dropna()
        if len(m) < top * 3:
            continue
        row = pd.Series(0.0, index=p.columns)
        row[m.nlargest(top).index] = 1 / top
        w.loc[d] = row
    return w.ffill().fillna(0.0)


def main():
    raw, fixed = clean_spikes(load_prices(UNIVERSE + ["SPY"], start="2004-01-01"))
    p = raw[UNIVERSE].loc["2005-01-01":]
    pf = p.ffill().fillna(0)
    alive = p.notna().astype(float)
    eqw = alive.div(alive.sum(axis=1), axis=0)
    ends = p.index.to_series().groupby(p.index.to_period("M")).max().values
    eqw_m = eqw.where(pd.Series(p.index.isin(ends), index=p.index), axis=0).ffill().fillna(0.0)          # poids égaux, rééquilibrage mensuel
    res = {"SPY (indice réel)": bt.run(raw[["SPY"]].loc[p.index], pd.DataFrame(1.0, index=p.index, columns=["SPY"])),
           "Les ~90 géants actuels à poids égaux (biais du survivant)": bt.run(pf, eqw_m),
           "Momentum : 10 meilleurs sur 12 mois sauf le dernier": bt.run(pf, momentum(p, 10)),
           "Momentum : 20 meilleurs": bt.run(pf, momentum(p, 20))}
    md = ["# Momentum sur les grandes actions américaines", "", f"Corrections de données : {fixed or 'aucune'}.", "",
          "| Stratégie | 2006-2015 | 2016+ | Perte max | Sharpe 2016+ |", "|---|---|---|---|---|"]
    for name, eq in res.items():
        a, b = eq["2006":"2015"], eq["2016":]
        ma, mb, mf = bt.metrics(a / a.iloc[0], P), bt.metrics(b / b.iloc[0], P), bt.metrics(eq["2006":] / eq["2006":].iloc[0], P)
        md.append(f"| {name} | {ma['rendement_annuel']:+.1%} | {mb['rendement_annuel']:+.1%} | {mf['perte_max']:.0%} | {mb['sharpe']:.2f} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_momentum_stocks_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
