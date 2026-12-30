"""Day trading — exercice : le rebond figé (−4 %, 15 min, 2 h, garde-fou −35 % sur 7 j) sur les autres cryptos cotées en EUR sur Revolut X,
avec les coûts de Revolut X : achat limité sans frais, revente 0,09 % + la moitié de l'écart mesuré le 26/12/2026 (nuit de Noël, écart large = hypothèse prudente).
Pas de réglage : on juge simplement 2018-2023 puis 2024-2026, comparé à BTC/ETH. Usage : python3 trading/daytrading/training_rebond_alts_revolut.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_panier_fictif import simulate

ECART = {"BTC": 0.0023, "ETH": 0.0021, "SOL": 0.0014, "DOGE": 0.0017, "ADA": 0.0047, "BNB": 0.0024, "LINK": 0.0003, "AVAX": 0.0029}
DEBUT = {"SOL": "2020-09-01", "AVAX": "2020-10-01", "DOGE": "2019-08-01"}


def main() -> None:
    md = ["# Rebond figé sur les cryptos en EUR de Revolut X (frais + écart du 26/12)", "",
          "| Actif | Écart mesuré | 2018-2023 (trades) | 2024-2026 (trades) | Gain moyen 24-26 |", "|---|---|---|---|---|"]
    for a, e in ECART.items():
        t = pd.DataFrame(simulate(bougies(f"{a}USDT", "15m", DEBUT.get(a, "2018-01-01"), "2026-12-24")))
        r = pd.Series((t.prix_vente / t.prix_achat * (1 - 0.0009 - e / 2) - 1).values, index=t.achat)
        x, y = r[r.index < "2024"], r[r.index >= "2024"]
        md.append(f"| {a} | {e:.2%} | {(1 + x).prod() - 1:+.0%} ({len(x)}) | {(1 + y).prod() - 1:+.0%} ({len(y)}) | {y.mean():+.2%} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_alts_revolut_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
