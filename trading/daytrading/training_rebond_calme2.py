"""Day trading — exercice : rebond « au calme » (leçon 114) élargi : BTC ET ETH, bougies de 5 min depuis 2018 (plus de trades pour juger).
Règle identique : après une bougie de 15 min à −3 % ou pire, attendre la 1re bougie de 5 min en hausse dans l'heure, acheter AU MARCHÉ
à l'ouverture de la bougie de 5 min suivante, revendre 2 h plus tard. Coût réel : frais 0,10 % × 2 + demi-amplitude de la 1re minute d'entrée.
Seuil testé aussi à −4 % et −5 %. Réglage 2018-2023, jugement 2024-2026. Usage : python3 trading/daytrading/training_rebond_calme2.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.moteur import FRAIS_BINANCE
from daytrading.training_cout_crise import first_minute_range


def trades(sym: str, m15: pd.DataFrame, m5: pd.DataFrame, drop: float) -> pd.DataFrame:
    sig = m15.index[(m15.close / m15.open - 1) <= -drop]
    rows, busy = [], pd.Timestamp("2000-01-01")
    for t in sig:
        start = t + pd.Timedelta(minutes=15)
        if start < busy:
            continue
        w = m5[(m5.index >= start) & (m5.index < start + pd.Timedelta(hours=1))]
        green = w[w.close > w.open]
        if green.empty:
            continue
        entry_t = green.index[0] + pd.Timedelta(minutes=5)
        exit_t = entry_t + pd.Timedelta(minutes=115)
        if entry_t not in m5.index or exit_t not in m5.index:
            continue
        rng = first_minute_range(sym, entry_t)
        gross = m5.close[exit_t] / m5.open[entry_t] - 1
        rows.append({"t": entry_t, "amplitude": rng, "net": (1 + gross) * (1 - rng / 2) * (1 - FRAIS_BINANCE) ** 2 - 1})
        busy = exit_t
    return pd.DataFrame(rows).set_index("t") if rows else pd.DataFrame(columns=["amplitude", "net"])


def tot(s: pd.Series) -> float:
    return (1 + s).prod() - 1


def main() -> None:
    md = ["# Rebond au calme : BTC et ETH, bougies de 5 min 2018-2026", "",
          "| Actif | Seuil | Trades 18-23 / 24-26 | 2018-2023 | 2024-2026 | Gain moyen 24-26 | Amplitude 1re min (méd.) |",
          "|---|---|---|---|---|---|---|"]
    years = {}
    for sym in ("BTCUSDT", "ETHUSDT"):
        m15 = bougies(sym, "15m", "2018-01-01", "2026-12-17")
        m5 = bougies(sym, "5m", "2018-01-01", "2026-12-17")
        for drop in (0.03, 0.04, 0.05):
            t = trades(sym, m15, m5, drop)
            a, b = t[t.index < "2024-01-01"], t[t.index >= "2024-01-01"]
            md.append(f"| {sym[:3]} | −{drop:.0%} | {len(a)} / {len(b)} | {tot(a.net):+.0%} | {tot(b.net):+.0%} | "
                      f"{b.net.mean() if len(b) else 0:+.2%} | {t.amplitude.median():.2%} |")
            if drop == 0.03:
                years[sym] = t
    md += ["", "## Seuil −3 % année par année", "", "| Année | BTC | ETH |", "|---|---|---|"]
    for y in range(2018, 2027):
        md.append(f"| {y} | " + " | ".join(
            f"{tot(g.net):+.1%} ({len(g)})" for g in (years[s][years[s].index.year == y] for s in years)) + " |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_calme2_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
