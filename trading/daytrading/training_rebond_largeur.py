"""Day trading — exercice : le rebond à −4 % est-il un effet GÉNÉRAL de la crypto ? Test sur les grosses cryptos de JANVIER 2022
(liste fixée avant le test, pour limiter le biais du survivant : on garde celles qui ont décliné depuis, et MATIC qui a été retiré en 2024).
Règles exactes de rebond_fictif.py, sans réglage. 2022-2023 (contrôle) et 2024-2026 (jugement). Frais Binance, et frais Kraken palier 2 avec sortie en limité.
Usage : python3 trading/daytrading/training_rebond_largeur.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_fictif import simulate

LISTE_2022 = "LTC LINK DOT AVAX MATIC ATOM TRX BCH UNI NEAR ETC FIL XLM ALGO".split()


def tot(s) -> float:
    return float((1 + pd.Series(s, dtype=float)).prod() - 1)


def main() -> None:
    md = ["# Rebond à −4 % sur les grosses cryptos de janvier 2022 (règles figées, aucun réglage)", "",
          "| Actif | Trades 22-23 / 24-26 | 2022-2023 | 2024-2026 | Gain moyen 24-26 | 2024-26 frais Kraken p2 limité | Actif gardé 2022-2026 |",
          "|---|---|---|---|---|---|---|"]
    allb, allk, pos = [], [], 0
    for a in LISTE_2022:
        try:
            df = bougies(a + "USDT", "15m", "2022-01-01", "2026-12-19")
        except Exception as e:
            md.append(f"| {a} | données indisponibles ({e}) | | | | | |")
            continue
        t = pd.DataFrame(simulate(df))
        if t.empty:
            md.append(f"| {a} | 0 / 0 | | | | | |")
            continue
        x, y = t[t.achat < "2024-01-01"], t[t.achat >= "2024-01-01"]
        k = y.prix_vente / y.prix_achat * 0.997 * 0.997 - 1
        allb += list(y.rendement)
        allk += list(k)
        pos += tot(y.rendement) > 0
        md.append(f"| {a} | {len(x)} / {len(y)} | {tot(x.rendement):+.0%} | {tot(y.rendement):+.0%} | {y.rendement.mean() if len(y) else 0:+.2%} | "
                  f"{tot(k):+.0%} | {df.close.iloc[-1] / df.close.iloc[0] - 1:+.0%} |")
    md += ["", f"2024-2026 : **{pos} actifs positifs sur {len(LISTE_2022)}** ; gain moyen par trade {pd.Series(allb).mean():+.2%} (Binance), "
           f"{pd.Series(allk).mean():+.2%} (Kraken palier 2, sortie en limité) sur {len(allb)} trades."]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_largeur_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
