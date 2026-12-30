"""Day trading — exercice : éviter les actifs en déclin durable (leçon 138). Règle fixée d'avance, sans réglage :
ne poser l'ordre de rebond à −4 % que si l'actif est au-dessus de sa moyenne 365 jours (clôture journalière de la VEILLE).
Testé sur 21 cryptos : BTC, ETH, le panier (SOL, BNB, XRP, DOGE, ADA) et les 14 grosses cryptos de janvier 2022. Frais Binance. Jugement 2024-2026.
Usage : python3 trading/daytrading/training_rebond_declin.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_fictif import simulate
from daytrading.training_rebond_largeur import LISTE_2022

ACTIFS = ["BTC", "ETH", "SOL", "BNB", "XRP", "DOGE", "ADA"] + LISTE_2022


def main() -> None:
    md = ["# Rebond à −4 % seulement au-dessus de la moyenne 365 jours (21 cryptos, 2024-2026, frais Binance)", "",
          "| Actif | Sans filtre (trades) | Avec filtre (trades) |", "|---|---|---|"]
    sans, avec, better = [], [], 0
    for a in ACTIFS:
        df = bougies(a + "USDT", "15m", "2022-01-01", "2026-12-19")
        d = df.close.resample("1D").last()
        ok = (d > d.rolling(365).mean()).shift(1).reindex(df.index, method="ffill").fillna(False).astype(bool)
        t = pd.DataFrame(simulate(df))
        t = t[t.achat >= "2024-01-01"]
        f = t[ok.reindex(t.achat).values] if len(t) else t
        r0, r1 = (1 + t.rendement).prod() - 1, (1 + f.rendement).prod() - 1
        sans += list(t.rendement)
        avec += list(f.rendement)
        better += r1 > r0
        md.append(f"| {a} | {r0:+.0%} ({len(t)}) | {r1:+.0%} ({len(f)}) |")
    s0, s1 = pd.Series(sans), pd.Series(avec)
    md += ["", f"Gain moyen par trade : sans filtre {s0.mean():+.2%} ({len(s0)} trades, {(s0 > 0).mean():.0%} gagnants) ; "
           f"avec filtre {s1.mean():+.2%} ({len(s1)} trades, {(s1 > 0).mean():.0%} gagnants). Filtre meilleur sur {better} actifs sur {len(ACTIFS)}."]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_declin_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
