"""Day trading — exercice décisif pour le rebond après chute (leçon 111) : quel est le VRAI coût d'entrée pendant une chute brutale ?
Pour chaque signal (bougie de 15 min à −3 % ou pire, BTC et ETH), on télécharge les bougies de 1 min autour de l'entrée et on mesure
l'amplitude de la première minute (proxy du glissement : demi-amplitude, en pire cas l'amplitude entière). Puis on rejoue la stratégie
avec ce coût d'entrée réaliste, année par année, et BTC+ETH combinés.
Usage : python3 trading/daytrading/training_cout_crise.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import numpy as np
import pandas as pd
import requests

from daytrading.donnees import bougies
from daytrading.moteur import FRAIS_BINANCE, bilan
from daytrading.training_rebond import rebound_decisions

API = "https://data-api.binance.vision/api/v3/klines"


def first_minute_range(symbol: str, t: pd.Timestamp) -> float:
    ms = int(t.timestamp() * 1000)
    k = requests.get(API, params={"symbol": symbol, "interval": "1m", "startTime": ms, "limit": 1}, timeout=30).json()
    if not k:
        return float("nan")
    o, h, l = float(k[0][1]), float(k[0][2]), float(k[0][3])
    return (h - l) / o


def trades_with_costs(df: pd.DataFrame, symbol: str, drop=0.03, hold=8, slip_mode="demi") -> pd.DataFrame:
    d = rebound_decisions(df, drop, hold)
    pos = d.shift(1).fillna(0)
    entries = df.index[(pos == 1) & (pos.shift(1).fillna(0) == 0)]
    rows = []
    for t in entries:
        i = df.index.get_loc(t)
        j = min(i + hold - 1, len(df) - 1)
        entry, exit_ = df.open.iloc[i], df.close.iloc[j]
        rng = first_minute_range(symbol, t)
        slip = {"aucun": 0.0, "demi": rng / 2, "entier": rng}[slip_mode]
        gross = exit_ / entry - 1
        net = (1 + gross) * (1 - slip) * (1 - FRAIS_BINANCE) ** 2 - 1
        rows.append({"entree": t, "brut": gross, "glissement": slip, "net": net})
    return pd.DataFrame(rows).set_index("entree")


def main():
    md = ["# Rebond après chute : avec le coût de crise RÉEL (amplitude de la 1re minute après le signal)", ""]
    allres = {}
    for sym in ("BTCUSDT", "ETHUSDT"):
        df = bougies(sym, "15m", "2018-01-01", "2026-12-14")
        t = trades_with_costs(df, sym, slip_mode="demi")
        t["net_pire"] = (1 + t.brut) * (1 - 2 * t.glissement) * (1 - FRAIS_BINANCE) ** 2 - 1
        allres[sym] = t
        md += [f"## {sym[:3]} : {len(t)} trades (chute de 3 %, revente après 2 h)", "",
               f"- Amplitude de la 1re minute après le signal : médiane **{2 * t.glissement.median():.2%}**, 90e centile {2 * t.glissement.quantile(.9):.2%}.",
               f"- Gain moyen par trade : brut {t.brut.mean():+.2%} ; net (frais + demi-amplitude) {t.net.mean():+.2%} ; net pire cas (amplitude entière) {t.net_pire.mean():+.2%}.",
               f"- Trades gagnants (net) : {(t.net > 0).mean():.0%}.", "",
               "| Année | Trades | Résultat net (frais + demi-amplitude) | Pire cas |", "|---|---|---|---|"]
        for y, g in t.groupby(t.index.year):
            md.append(f"| {y} | {len(g)} | {(1 + g.net).prod() - 1:+.1%} | {(1 + g.net_pire).prod() - 1:+.1%} |")
        md.append("")
    both = pd.concat([allres["BTCUSDT"].assign(a="BTC"), allres["ETHUSDT"].assign(a="ETH")]).sort_index()
    md += ["## BTC + ETH (chaque trade avec la moitié du capital)", "",
           f"- 2018-2023 : {(1 + both[:'2023'].net / 2).prod() ** (1 / 6) - 1:+.1%}/an ; 2024-2026 : {(1 + both['2024':].net / 2).prod() ** (1 / 2.95) - 1:+.1%}/an "
           f"({len(both['2024':])} trades)."]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_cout_crise_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
