"""Day trading — exercice : le coût réel d'entrée de la stratégie de compétition (retour au VWAP k=2, BTC 15 min).
Pour chaque entrée 2018-2026 : amplitude de la 1re minute (Binance, bougies de 1 min) ; on rejoue avec frais + demi-amplitude.
Usage : python3 trading/daytrading/training_cout_vwap.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.moteur import FRAIS_BINANCE, backtest
from daytrading.training_cout_crise import first_minute_range
from daytrading.training_vwap import vwap_decisions


def main():
    df = bougies("BTCUSDT", "15m", "2018-01-01", "2026-12-15")
    res = backtest(df, vwap_decisions(df, 2.0), cout=0.0)
    pos = res.position
    starts = df.index[(pos == 1) & (pos.shift(1).fillna(0) == 0)]
    tid = (pos.diff() > 0).cumsum()[pos > 0]
    gross = (1 + res.rendement[pos > 0]).groupby(tid).prod() - 1
    gross.index = starts[: len(gross)]
    rng = pd.Series({t: first_minute_range("BTCUSDT", t) for t in gross.index})
    net = (1 + gross) * (1 - rng / 2) * (1 - FRAIS_BINANCE) ** 2 - 1
    net_old = (1 + gross) * (1 - 0.0001) ** 2 * (1 - FRAIS_BINANCE) ** 2 - 1
    md = ["# Coût réel d'entrée de la stratégie de compétition (retour au VWAP, BTC)", "",
          f"- {len(gross)} trades 2018-2026. Amplitude de la 1re minute d'entrée : médiane **{rng.median():.2%}**, 90e centile {rng.quantile(.9):.2%} "
          "(contre 0,88 % pour le rebond après chute, leçon 113).",
          f"- Gain moyen par trade : brut {gross.mean():+.2%} ; net avec écart de 0,01 % {net_old.mean():+.2%} ; **net avec coût réel {net.mean():+.2%}**.",
          f"- Total 2024-2026 : {(1 + net_old['2024':]).prod() - 1:+.1%} (hypothèse d'origine) → **{(1 + net['2024':]).prod() - 1:+.1%} (coût réel)** ; "
          f"2018-2023 : {(1 + net_old[:'2023']).prod() - 1:+.1%} → {(1 + net[:'2023']).prod() - 1:+.1%}.", ""]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_cout_vwap_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
