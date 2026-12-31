"""Day trading — exercice : les exécutions d'UNE minute de la règle « plus haut de l'heure » (leçon 164) auraient-elles servi un ordre de 250 € ?
Pour chaque exécution 2024-2026 (BTC, ETH), sur les bougies de 1 min de Binance : volume échangé SOUS la limite, estimé en supposant le volume
réparti uniformément entre le plus bas et le plus haut de chaque minute. Un ordre limité n'est servi qu'après ceux placés avant lui au même prix :
on exige un volume sous la limite d'au moins 100 fois l'ordre (Revolut X traite une petite fraction du volume de Binance).
Usage : python3 trading/daytrading/training_plushaut_file_attente.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import _fetch, bougies
from daytrading.rebond_plushaut_fictif import PENETRATION, simulate

ORDRE_USD = 270.0


def volume_sous(symbol: str, t: pd.Timestamp, limit: float) -> tuple[int, float]:
    a = int(t.timestamp() * 1000)
    rows = _fetch(symbol, "1m", a, a + 15 * 60_000 - 1)
    mins, usd = 0, 0.0
    for r in rows:
        hi, lo, vol = float(r[2]), float(r[3]), float(r[5])
        if lo < limit * (1 - PENETRATION):
            mins += 1
        if lo < limit and hi > lo:
            usd += vol * (min(limit, hi) - lo) / (hi - lo) * (limit + lo) / 2
    return mins, usd


def main() -> None:
    md = ["# File d'attente : volume échangé sous la limite lors des exécutions 2024-2026 (règle plus haut de l'heure)", "",
          "| Actif | Exécution | Minutes sous la limite | Volume sous la limite (k$) | × ordre de 250 € | Gain du trade |", "|---|---|---|---|---|---|"]
    synth = []
    for s in ("BTCUSDT", "ETHUSDT"):
        t = pd.DataFrame(simulate(bougies(s, "15m", "2023-12-20", "2026-12-24")))
        t = t[t.achat >= "2024-01-01"]
        ok = []
        for r in t.itertuples():
            m, usd = volume_sous(s, r.achat, r.prix_achat)
            ok.append((m, usd / ORDRE_USD, r.rendement))
            md.append(f"| {s[:3]} | {r.achat:%d/%m/%Y %H:%M} | {m} | {usd / 1000:,.0f} | {usd / ORDRE_USD:,.0f} | {r.rendement:+.2%} |")
        d = pd.DataFrame(ok, columns=["m", "x", "r"])
        sur = d[d.x >= 100]
        synth.append(f"{s[:3]} : {len(sur)}/{len(d)} exécutions avec au moins 100 fois l'ordre sous la limite ; résultat de celles-ci "
                     f"{(1 + sur.r).prod() - 1:+.0%} contre {(1 + d.r).prod() - 1:+.0%} pour toutes ; parmi les exécutions d'une minute : "
                     f"{((d.m <= 1) & (d.x >= 100)).sum()}/{(d.m <= 1).sum()} passent le seuil.")
    md += [""] + [f"- {x}" for x in synth]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_plushaut_file_attente_results.md").write_text(out)
    print("\n".join(synth))


if __name__ == "__main__":
    main()
