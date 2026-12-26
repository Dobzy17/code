"""Day trading — exercice : retirer définitivement une crypto du panier de rebond quand son PRIX a perdu 50 % depuis l'entrée dans le panier.
Règle fixée d'avance. Panier composé à une date (01/01/2021 ou 01/01/2022) avec les cryptos alors connues, dont LUNA et FTT ;
2 000 $ par crypto, rebond figé (garde-fou −35 % sur 7 j, frais du panier fictif). Fin de LUNA : dernière bougie Binance (13/05/2022) ;
l'argent encore placé est compté à la valeur de la dernière revente (le rebond est en liquide hors trade : ce n'est pas le prix de LUNA qui ruine, c'est les trades).
Usage : python3 trading/daytrading/training_panier_retrait.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_panier_fictif import simulate

FIN = {"LUNA": "2022-05-13", "FTT": "2022-11-30"}


def valeur(a: str, start: str, retrait: bool) -> tuple[float, str]:
    df = bougies(f"{a}USDT", "15m", start, FIN.get(a, "2026-12-24"))
    t = pd.DataFrame(simulate(df))
    note = ""
    if retrait:
        ref = df.close.iloc[0]
        sous = df.index[df.close < 0.5 * ref]
        if len(sous):
            t = t[t.achat < sous[0]]
            note = f"retirée le {sous[0]:%d/%m/%Y}"
    return 2000 * (1 + t.rendement).prod(), note


def main() -> None:
    md = ["# Panier de rebond : retrait définitif d'une crypto après −50 % de prix", ""]
    for start, actifs in (("2021-01-01", ["BTC", "ETH", "BNB", "XRP", "ADA", "DOGE", "LINK", "FTT"]),
                          ("2022-01-01", ["SOL", "BNB", "XRP", "ADA", "DOGE", "LUNA", "AVAX", "FTT"])):
        md += [f"## Panier composé le {start[8:]}/{start[5:7]}/{start[:4]}", "", "| Crypto | Sans retrait ($) | Avec retrait ($) | Retrait |", "|---|---|---|---|"]
        s0 = s1 = 0.0
        for a in actifs:
            v0, _ = valeur(a, start, False)
            v1, note = valeur(a, start, True)
            s0, s1 = s0 + v0, s1 + v1
            md.append(f"| {a} | {v0:,.0f} | {v1:,.0f} | {note or '—'} |")
        md += [f"| **Total** (mise {2000 * len(actifs):,} $) | **{s0:,.0f}** | **{s1:,.0f}** | |", ""]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_panier_retrait_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
