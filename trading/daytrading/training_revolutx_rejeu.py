"""Day trading — exercice : rejouer les deux règles de rebond (−4 % sous la dernière clôture ; −6 % sous le plus haut de l'heure) sur les VRAIES bougies
de Revolut X (décembre 2026) et sur celles de Binance aux mêmes dates : mêmes achats ? mêmes résultats ? Coûts Revolut X.
Usage : python3 trading/daytrading/training_revolutx_rejeu.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from daytrading.donnees import bougies
from daytrading.revolutx_bougies import bougies_revolutx
from daytrading.training_rebond_seuils_revolut import sim


def main() -> None:
    md = ["# Rebonds rejoués sur les bougies de Revolut X et de Binance (décembre 2026, coûts Revolut X)", "",
          "| Actif | Règle | Binance : achats (gain) | Revolut X : achats (gain) | Achats communs (±15 min) |", "|---|---|---|---|---|"]
    for a in ("BTC", "ETH"):
        rx = bougies_revolutx(f"{a}-EUR", 15)
        bn = bougies(f"{a}USDT", "15m", str(rx.index.min().date()), "2026-12-30")
        bn = bn[bn.index <= rx.index.max()]
        for lab, x, w in (("−4 % dernière clôture", 0.04, 1), ("−6 % plus haut 1 h", 0.06, 4)):
            rb, rr = sim(bn, x, w), sim(rx, x, w)
            comm = sum(any(abs((t - u).total_seconds()) <= 900 for u in rr.index) for t in rb.index)
            f = lambda r: f"{len(r)} ({(1 + r).prod() - 1:+.1%})"
            md.append(f"| {a} | {lab} | {f(rb)} | {f(rr)} | {comm} |")
            for t, v in rb.items():
                md.append(f"|  | achat Binance | {t:%d/%m %H:%M} {v:+.2%} | {' / '.join(f'{u:%d/%m %H:%M} {rr[u]:+.2%}' for u in rr.index if abs((t - u).total_seconds()) <= 900) or 'non servi'} | |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_revolutx_rejeu_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
