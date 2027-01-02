"""Exercice (hors crypto) : suivi de tendance sur 10 ETF avec RISQUE ÉGAL par marché (volatilité cible) au lieu de poids égaux.
Signal : clôture de la veille au-dessus de sa moyenne 200 jours → marché détenu. Poids égaux : 1/10 par marché détenu.
Volatilité cible : poids = (10 % / volatilité 60 j) / 10, plafonné à 1/5 par marché, total ≤ 100 % (le reste en liquide, 0 %). Coût 0,05 % par variation de poids.
Période 2008-2026 (Yahoo, quotidien), comparée à SPY gardé. Usage : python3 trading/training_tendance_volcible.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

ETF = ["SPY", "QQQ", "IWM", "EFA", "EEM", "TLT", "IEF", "GLD", "DBC", "VNQ"]


def stats(r: pd.Series) -> str:
    eq = (1 + r).cumprod()
    an = eq.iloc[-1] ** (252 / len(r)) - 1
    dd = (eq / eq.cummax() - 1).min()
    return f"{an:+.1%}/an, vol {r.std() * np.sqrt(252):.0%}, pire recul {dd:.0%}"


def main() -> None:
    px = yf.download(ETF, start="2007-01-01", progress=False, auto_adjust=True)["Close"].dropna()
    ret = px.pct_change().fillna(0)
    on = (px > px.rolling(200).mean()).shift(1, fill_value=False)
    vol = ret.rolling(60).std().shift(1) * np.sqrt(252)
    w_eq = on / len(ETF)
    w_vc = (on * (0.10 / vol).clip(upper=2.0) / len(ETF)).clip(upper=0.2)
    w_vc = w_vc.div(w_vc.sum(axis=1).clip(lower=1), axis=0)
    res = {}
    for lab, w in (("Poids égaux", w_eq), ("Volatilité cible", w_vc)):
        w = w.fillna(0)
        r = (w * ret).sum(axis=1) - w.diff().abs().sum(axis=1) * 0.0005
        res[lab] = r[r.index >= "2008-01-01"]
    spy = ret.SPY[ret.index >= "2008-01-01"]
    md = ["# Suivi de tendance sur 10 ETF : poids égaux contre volatilité cible (2008-2026)", ""]
    for lab, r in res.items():
        md.append(f"- {lab} : {stats(r)} ; 2008-2016 {stats(r[r.index < '2017'])} ; 2017-2026 {stats(r[r.index >= '2017'])}")
    md.append(f"- SPY gardé : {stats(spy)} ; 2008-2016 {stats(spy[spy.index < '2017'])} ; 2017-2026 {stats(spy[spy.index >= '2017'])}")
    out = "\n".join(md) + "\n"
    Path("training_tendance_volcible_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
