"""Bourse : momentum entre PAYS européens (ETF iShares par pays, cotés depuis 1996 : un indice de pays ne « disparaît » pas,
donc pas de biais du survivant). Chaque mois : 3 pays les plus forts sur 12 mois sauf le dernier, contre les 10 pays à poids égaux.
En PEA, l'équivalent passerait par des ETF pays européens éligibles. Frais 0,20 %.
Usage : python3 trading/training_europe_countries.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd

import backtest as bt
from data import load_prices

P = 252
COUNTRIES = {"EWG": "Allemagne", "EWQ": "France", "EWU": "Royaume-Uni", "EWI": "Italie", "EWP": "Espagne", "EWN": "Pays-Bas",
             "EWD": "Suède", "EWL": "Suisse", "EWK": "Belgique", "EWO": "Autriche"}


def momentum_w(p: pd.DataFrame, top: int, skip: int = 21, look: int = 252) -> pd.DataFrame:
    mom = p.shift(skip) / p.shift(look) - 1
    ends = p.index.to_series().groupby(p.index.to_period("M")).max().values
    w = pd.DataFrame(float("nan"), index=p.index, columns=p.columns)
    for d in ends:
        m = mom.loc[d].dropna()
        if len(m) >= top * 2:
            row = pd.Series(0.0, index=p.columns)
            row[m.nlargest(top).index] = 1 / top
            w.loc[d] = row
    return w.ffill().fillna(0.0)


def main():
    p = load_prices(list(COUNTRIES), start="1997-01-01").dropna()
    ends = p.index.to_series().groupby(p.index.to_period("M")).max().values
    eqw = pd.DataFrame(1 / len(COUNTRIES), index=p.index, columns=p.columns).where(
        pd.Series(p.index.isin(ends), index=p.index), axis=0).ffill().fillna(0.0)
    variants = {"10 pays à poids égaux": eqw, "Top 3 pays (momentum 12 mois sauf le dernier)": momentum_w(p, 3),
                "Top 5 pays": momentum_w(p, 5), "Top 3, momentum 6 mois": momentum_w(p, 3, look=126)}
    md = ["# Momentum entre pays européens (10 ETF pays)", "", f"{p.index[0].date()} → {p.index[-1].date()}.", "",
          "| Variante | 1999-2012 | 2013+ | Perte max | Sharpe 2013+ |", "|---|---|---|---|---|"]
    for name, w in variants.items():
        eq = bt.run(p, w)
        x, y = eq["1999":"2012"], eq["2013":]
        mx, my, mf = bt.metrics(x / x.iloc[0], P), bt.metrics(y / y.iloc[0], P), bt.metrics(eq["1999":] / eq["1999":].iloc[0], P)
        md.append(f"| {name} | {mx['rendement_annuel']:+.1%} | {my['rendement_annuel']:+.1%} | {mf['perte_max']:.0%} | {my['sharpe']:.2f} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_europe_countries_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
