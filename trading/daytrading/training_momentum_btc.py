"""Day trading — exercice : « momentum intraday » de Bitcoin (Shen, Urquhart & Wang, Financial Review 2022) : la première demi-heure de la journée
(UTC) prédit la dernière. Règle fixée d'avance : à 23 h 30 UTC, acheter si 00 h 00 → 00 h 30 a monté (sinon rien : pas de vente à découvert sur Revolut X),
revendre à minuit. Variante papier : prendre aussi la position vendeuse. Coût : deux ordres au marché sur Revolut X = 2 × 0,09 % + 0,05 % d'écart.
Données Binance 30 min (à partir des bougies de 15 min), réglage aucun, 2018-2023 puis 2024-2026. Usage : python3 trading/daytrading/training_momentum_btc.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies

COUT = 2 * 0.0009 + 0.0005


def main() -> None:
    md = ["# Momentum intraday de Bitcoin : la 1re demi-heure (UTC) prédit-elle la dernière ?", "",
          "| Actif | Gain moyen par jour, achat+vente, sans frais | Achat seul 2018-23 (avec frais) | Achat seul 2024-26 (avec frais) | Jours gagnants (achat seul) |", "|---|---|---|---|---|"]
    for s in ("BTCUSDT", "ETHUSDT"):
        df = bougies(s, "15m", "2018-01-01", "2026-12-24")
        d = df.resample("30min").agg({"open": "first", "close": "last"}).dropna()
        first = d[(d.index.hour == 0) & (d.index.minute == 0)]
        last = d[(d.index.hour == 23) & (d.index.minute == 30)]
        r1 = pd.Series((first.close / first.open - 1).values, index=first.index.date)
        rl = pd.Series((last.close / last.open - 1).values, index=last.index.date)
        j = pd.DataFrame({"r1": r1, "rl": rl}).dropna()
        both = (j.r1.apply(lambda v: 1 if v > 0 else -1) * j.rl).mean()
        lo = j[j.r1 > 0].rl - COUT
        a, b = lo[pd.to_datetime(lo.index) < "2024"], lo[pd.to_datetime(lo.index) >= "2024"]
        md.append(f"| {s[:3]} | {both:+.3%} | {(1 + a).prod() - 1:+.0%} | {(1 + b).prod() - 1:+.0%} | {(lo > 0).mean():.0%} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_momentum_btc_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
