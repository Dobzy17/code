"""Day trading — exercice : jusqu'à quel écart achat/vente le rebond figé BTC/ETH reste-t-il gagnant sur Revolut X ?
Revente au marché : 0,09 % de frais + moitié de l'écart. On fait varier l'écart de 0 à 2 % (l'écart s'élargit pendant les chutes ;
le 26/12/2026 il était de 0,23 % contre 0,05 % d'habitude). Usage : python3 trading/daytrading/training_rebond_ecart_limite.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_fictif import simulate


def main() -> None:
    md = ["# Rebond figé : gain selon l'écart achat/vente payé à la revente (frais Revolut X)", "",
          "| Écart | BTC 2018-23 | BTC 2024-26 | ETH 2018-23 | ETH 2024-26 |", "|---|---|---|---|---|"]
    g = {}
    for s in ("BTCUSDT", "ETHUSDT"):
        t = pd.DataFrame(simulate(bougies(s, "15m", "2018-01-01", "2026-12-24")))
        g[s] = pd.Series((t.prix_vente / t.prix_achat).values, index=t.achat)
    for e in (0.0, 0.0005, 0.0023, 0.005, 0.01, 0.02):
        cells = []
        for s in g:
            for p in (g[s][g[s].index < "2024"], g[s][g[s].index >= "2024"]):
                cells.append(f"{(p * (1 - 0.0009 - e / 2)).prod() - 1:+.0%}")
        md.append(f"| {e:.2%} | " + " | ".join(cells) + " |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_ecart_limite_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
