"""Day trading — exercice : faut-il couper les rebonds le week-end ? L'écart de Revolut X la nuit monte à ~0,2 % les week-ends et jours de fête
(contre ~0,05 % en semaine, revolutx_carnet.csv). Règle à −4 % et règle « plus haut de l'heure −6 % », BTC/ETH : résultats des achats faits en semaine
(écart 0,05 %) et le week-end (écart 0,20 %, hypothèse prudente). Pas de réglage. Usage : python3 trading/daytrading/training_rebond_weekend.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.training_rebond_seuils_revolut import COUT, sim


def main() -> None:
    md = ["# Rebonds : semaine contre week-end (écart 0,05 % / 0,20 %)", "",
          "| Actif | Règle | Semaine 2018-23 | Semaine 2024-26 (trades) | Week-end 2018-23 | Week-end 2024-26 (trades) | Gain moyen week-end 24-26 |", "|---|---|---|---|---|---|---|"]
    for s in ("BTCUSDT", "ETHUSDT"):
        df = bougies(s, "15m", "2018-01-01", "2026-12-24")
        for lab, x, w in (("−4 %", 0.04, 1), ("plus haut −6 %", 0.06, 4)):
            r = sim(df, x, w)                                     # coûts déjà inclus : 0,12 % (frais + 0,03 % d'écart)
            we = r.index.dayofweek >= 5
            r = r.where(~we, (1 + r) / (1 - COUT) * (1 - 0.0009 - 0.001) - 1)
            f = lambda p: f"{(1 + p).prod() - 1:+.0%}"
            a = r.index < "2024"
            md.append(f"| {s[:3]} | {lab} | {f(r[~we & a])} | {f(r[~we & ~a])} ({(~we & ~a).sum()}) | {f(r[we & a])} | {f(r[we & ~a])} ({(we & ~a).sum()}) | {r[we & ~a].mean():+.2%} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_weekend_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
