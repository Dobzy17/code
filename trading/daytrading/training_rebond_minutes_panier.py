"""Day trading — exercice : pour le panier (SOL, BNB, XRP, DOGE, ADA), combien de MINUTES le prix reste-t-il 0,2 % sous la limite à −4 % ?
Même mesure que la leçon 122 pour BTC/ETH (bougies de 1 min de Binance, dans la bougie de 15 min d'exécution), 2024-2026.
Usage : python3 trading/daytrading/training_rebond_minutes_panier.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_panier_fictif import SYMBOLS, simulate
from daytrading.training_rebond_seuils import minutes_below


def main() -> None:
    md = ["# Panier : durée réelle sous la limite (bougies de 1 min, 2024-2026)", ""]
    for sym in SYMBOLS:
        t = pd.DataFrame(simulate(bougies(sym, "15m", "2023-12-20", "2026-12-19")))
        t = t[t.achat >= "2024-01-01"].copy()
        # prix d'achat = la limite (ou l'ouverture si elle est plus basse, cas très rare)
        t["minutes"] = [minutes_below(sym, ts, p) for ts, p in zip(t.achat, t.prix_achat)]
        one = t[t.minutes <= 1]
        tot = lambda s: (1 + s).prod() - 1
        md.append(f"- {sym[:-4]} : {len(t)} exécutions ; médiane **{t.minutes.median():.0f} min** sous la limite ; une seule minute : {len(one)} "
                  f"({len(one) / max(len(t), 1):.0%}) ; résultat {tot(t.rendement):+.0%}, sans les exécutions d'une minute {tot(t[t.minutes > 1].rendement):+.0%}.")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_minutes_panier_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
