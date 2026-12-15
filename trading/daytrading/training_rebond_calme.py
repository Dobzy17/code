"""Day trading — exercice : rebond après chute, mais en attendant le CALME : après une bougie de 15 min à −3 % ou pire (BTC),
attendre la première bougie de 5 min en hausse (clôture > ouverture) dans l'heure qui suit, acheter à l'ouverture de la bougie de 5 min suivante,
revendre 2 h plus tard. Coût : frais 0,10 % × 2 + demi-amplitude de la 1re minute d'entrée (mesurée sur Binance). 2022-2026 (bougies de 5 min).
Usage : python3 trading/daytrading/training_rebond_calme.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.moteur import FRAIS_BINANCE
from daytrading.training_cout_crise import first_minute_range


def main():
    m15 = bougies("BTCUSDT", "15m", "2022-01-01", "2026-12-14")
    m5 = bougies("BTCUSDT", "5m", "2022-01-01", "2026-12-14")
    sig = m15.index[(m15.close / m15.open - 1) <= -0.03]
    rows, busy_until = [], pd.Timestamp("2000-01-01")
    for t in sig:
        start = t + pd.Timedelta(minutes=15)
        if start < busy_until:
            continue
        w = m5[(m5.index >= start) & (m5.index < start + pd.Timedelta(hours=1))]
        green = w[w.close > w.open]
        if green.empty:
            continue
        entry_t = green.index[0] + pd.Timedelta(minutes=5)
        if entry_t not in m5.index:
            continue
        exit_t = entry_t + pd.Timedelta(hours=2) - pd.Timedelta(minutes=5)
        if exit_t not in m5.index:
            continue
        entry, exit_ = m5.open[entry_t], m5.close[exit_t]
        rng = first_minute_range("BTCUSDT", entry_t)
        gross = exit_ / entry - 1
        rows.append({"entree": entry_t, "brut": gross, "amplitude": rng,
                     "net": (1 + gross) * (1 - rng / 2) * (1 - FRAIS_BINANCE) ** 2 - 1})
        busy_until = exit_t
    t = pd.DataFrame(rows).set_index("entree")
    md = ["# Rebond après chute en attendant le calme (BTC, 2022-2026)", "",
          f"- {len(t)} trades. Amplitude de la 1re minute d'entrée : médiane **{t.amplitude.median():.2%}** (contre 0,88 % en entrant tout de suite, leçon 113).",
          f"- Gain moyen par trade : brut {t.brut.mean():+.2%}, net {t.net.mean():+.2%} ; gagnants {(t.net > 0).mean():.0%}.", "",
          "| Année | Trades | Résultat net |", "|---|---|---|"]
    md += [f"| {y} | {len(g)} | {(1 + g.net).prod() - 1:+.1%} |" for y, g in t.groupby(t.index.year)]
    md.append(f"\nTotal 2022-2026 : {(1 + t.net).prod() - 1:+.1%} ; BTC gardé sur la même période : "
              f"{m15.close.iloc[-1] / m15.close.iloc[0] - 1:+.0%}.")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_calme_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
