"""Day trading — exercice : le rebond en ordre limité résiste-t-il aux FRAIS DE KRAKEN PRO (la plateforme prévue pour l'argent réel) ?
Grille Kraken Pro depuis juillet 2026 (blog et page d'aide Kraken, vérifiées le 20/12/2026) :
palier 1 (petit compte) 0,40 % maker / 0,80 % taker ; palier 2 (≥ 2 500 $ de volume sur 30 j) 0,30 % / 0,60 %.
Entrée = ordre limité (maker). Sortie au marché (taker) ou en ordre limité posé à l'ouverture de la bougie de sortie (maker, en supposant qu'il passe).
Prix Binance (Kraken ne donne que 720 bougies d'historique), règles de rebond_fictif.py. Période jugée : 2024-2026.
Usage : python3 trading/daytrading/training_rebond_frais_kraken.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_fictif import simulate

GRILLES = {"Binance (référence)": (0.001, 0.0011), "Kraken palier 1, sortie au marché": (0.004, 0.008),
           "Kraken palier 1, sortie en limité": (0.004, 0.004), "Kraken palier 2, sortie au marché": (0.003, 0.006),
           "Kraken palier 2, sortie en limité": (0.003, 0.003)}


def main() -> None:
    syms = ("BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT", "DOGEUSDT", "ADAUSDT")
    gross = {}
    for s in syms:
        t = pd.DataFrame(simulate(bougies(s, "15m", "2023-12-20", "2026-12-19")))
        t = t[t.achat >= "2024-01-01"]
        gross[s] = (t.prix_vente / t.prix_achat).values            # rapport de prix brut, sans aucun frais
    md = ["# Rebond à −4 % avec les frais de Kraken Pro (2024-2026)", "",
          "| Frais | " + " | ".join(s[:-4] for s in syms) + " | Moyenne par trade (tous) |", "|---|" + "---|" * (len(syms) + 1)]
    for lab, (mk, tk) in GRILLES.items():
        cells, allr = [], []
        for s in syms:
            r = gross[s] * (1 - mk) * (1 - tk) - 1
            allr += list(r)
            cells.append(f"{(1 + pd.Series(r)).prod() - 1:+.0%}")
        md.append(f"| {lab} | " + " | ".join(cells) + f" | {pd.Series(allr).mean():+.2%} |")
    md.append(f"\nNombre de trades : " + ", ".join(f"{s[:-4]} {len(gross[s])}" for s in syms) + ".")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_frais_kraken_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
