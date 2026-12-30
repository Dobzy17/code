"""Crypto : au retour de la tendance, acheter d'un coup (actuel) ou en 3 fois sur 3 jours ? Sorties toujours d'un coup.
Satellite BTC/ETH, SMA150 ±3 %, frais 0,25 % par ordre (3 ordres = 3 fois les frais sur des montants 3 fois plus petits).
Usage : python3 trading/training_entry_split.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd

import backtest as bt
import strategies as st
from data import clean_spikes, load_prices
from research import daily


def staged(w: pd.DataFrame, days: int) -> pd.DataFrame:
    """Montée progressive vers la cible en `days` jours ; sortie immédiate."""
    out = w.copy() * 0.0
    for c in w.columns:
        cur, prev = 0.0, 0.0
        vals = []
        for tgt in w[c].values:
            if tgt <= 0:
                cur = 0.0
            elif tgt > cur:
                cur = min(tgt, cur + tgt / days)
            vals.append(cur)
        out[c] = vals
    return out


def main():
    raw, _ = clean_spikes(load_prices(["BTC-USD", "ETH-USD"], start="2014-01-01"))
    p = daily(raw).loc["2017-11-09":].dropna()
    w = st.trend_band(p, 150, 0.03)
    md = ["# Racheter d'un coup ou progressivement quand la tendance revient ?", "",
          "| Entrée | 2018-07 → 2020 | 2021+ | Perte max | Ordres |", "|---|---|---|---|---|"]
    for name, ww in (("D'un coup (actuel)", w), ("En 3 jours", staged(w, 3)), ("En 5 jours", staged(w, 5)), ("En 10 jours", staged(w, 10))):
        eq = bt.run(p, ww, cost_bps=25)
        a, b, f = eq["2018-07-01":"2020-12-31"], eq["2021-01-01":], eq["2018-07-01":]
        ma, mb, mf = bt.metrics(a / a.iloc[0]), bt.metrics(b / b.iloc[0]), bt.metrics(f / f.iloc[0])
        n = int((ww.diff().abs() > 1e-9).sum().sum())
        md.append(f"| {name} | {ma['rendement_annuel']:+.1%} | {mb['rendement_annuel']:+.1%} | {mf['perte_max']:.0%} | {n} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_entry_split_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
