"""Crypto (information) : après le krach de décembre 2026, à quel prix la règle redeviendrait-elle « investie » (moyenne 150 j × 1,03),
dans 30, 60 et 90 jours, selon que le prix reste plat, remonte de 2 %/semaine, ou baisse encore de 1 %/semaine ?
Usage : python3 trading/training_reentry.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import pandas as pd

from live.kraken_data import daily_closes


def main():
    md = ["# Quand la règle reviendrait-elle à l'achat ? (simulation de scénarios, pas une prévision)", "",
          "| Actif | Prix actuel | Seuil d'achat aujourd'hui | Scénario | Seuil dans 30 j | 60 j | 90 j | Premier jour d'achat dans le scénario |",
          "|---|---|---|---|---|---|---|---|"]
    for t in ("BTC-USD", "ETH-USD"):
        s = daily_closes(t)
        last = s.iloc[-1]
        for lab, weekly in (("prix plat", 0.0), ("remontée de 2 %/semaine", 0.02), ("baisse de 1 %/semaine", -0.01)):
            future = pd.Series(last * (1 + weekly) ** (np.arange(1, 121) / 7), index=pd.date_range(s.index[-1] + pd.Timedelta(days=1), periods=120))
            full = pd.concat([s, future])
            thr = full.rolling(150).mean() * 1.03
            fut_thr = thr.loc[future.index]
            buy = future[future > fut_thr]
            first = buy.index[0].date() if len(buy) else "pas avant 120 jours"
            md.append(f"| {t} | {last:,.0f} $ | {thr.loc[s.index[-1]]:,.0f} $ | {lab} | {fut_thr.iloc[29]:,.0f} $ | {fut_thr.iloc[59]:,.0f} $ | "
                      f"{fut_thr.iloc[89]:,.0f} $ | {first} |")
    md += ["", "_Le seuil baisse avec le temps (les prix élevés de l'été sortent de la moyenne), mais un prix PLAT ne suffit jamais : la moyenne finit par "
           "rejoindre le prix, qui ne la dépasse donc jamais de 3 %. Il faut une vraie remontée pour que le robot rachète (environ 3 mois à +2 %/semaine)._"]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_reentry_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
