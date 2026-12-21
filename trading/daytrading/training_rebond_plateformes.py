"""Day trading — exercice : rebond à −4 % (BTC, ETH), sortie en ORDRE LIMITÉ réaliste, et comparaison des plateformes accessibles en France.
Sortie réaliste : au bout de 2 h, ordre de vente limité au prix de la dernière clôture ; servi seulement si le plus haut le DÉPASSE de 0,2 %
dans les 4 bougies de 15 min suivantes (1 h) ; sinon vente au marché à l'ouverture suivante (frais taker). Pas d'hypothèse « servi d'office ».
Frais d'entrée de gamme (maker / taker), sources secondaires le 21/12/2026, À VÉRIFIER sur les pages officielles avant tout argent réel :
Binance 0,10/0,10 ; Bitpanda 0,10/0,15 ; Bitstamp 0,30/0,40 ; Kraken Pro 0,40/0,80 (officiel, juillet 2026) ; Coinbase Advanced 0,50/0,90.
Période : 2018-2023 et 2024-2026, règles d'entrée de rebond_fictif.py. Usage : python3 trading/daytrading/training_rebond_plateformes.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies

DROP, PEN, HOLD, WAIT = 0.04, 0.002, 8, 4
PLATEFORMES = {"Binance": (0.001, 0.001), "Bitpanda": (0.001, 0.0015), "Bitstamp": (0.003, 0.004),
               "Kraken Pro": (0.004, 0.008), "Coinbase Advanced": (0.005, 0.009)}


def trades(df: pd.DataFrame) -> pd.DataFrame:
    """Par trade : prix d'achat, prix de vente au marché (référence), prix de vente limité s'il est servi (sinon prix au marché tardif)."""
    lo, hi, opn, close = (df[x].to_numpy(float) for x in ("low", "high", "open", "close"))
    rows, i, n = [], 0, len(df)
    while i < n - HOLD - WAIT - 2:
        limit = close[i] * (1 - DROP)
        if lo[i + 1] < limit * (1 - PEN):
            entry, j = min(limit, opn[i + 1]), i + 1 + HOLD
            ask = close[j - 1]
            filled = next((k for k in range(j, j + WAIT) if hi[k] > ask * (1 + PEN)), None)
            if filled is not None:
                exit_px, maker, end = max(ask, opn[filled]), True, filled + 1
            else:
                exit_px, maker, end = opn[j + WAIT], False, j + WAIT
            rows.append({"t": df.index[i + 1], "entree": entry, "marche": opn[j], "sortie": exit_px, "maker": maker})
            i = end
        else:
            i += 1
    return pd.DataFrame(rows).set_index("t")


def tot(s: pd.Series) -> float:
    return float((1 + s).prod() - 1)


def main() -> None:
    md = ["# Rebond à −4 % : sortie en ordre limité réaliste et frais des plateformes", ""]
    res = {}
    for sym in ("BTCUSDT", "ETHUSDT"):
        t = trades(bougies(sym, "15m", "2018-01-01", "2026-12-19"))
        res[sym] = t
        b = t[t.index >= "2024-01-01"]
        md.append(f"- {sym[:3]} : ordre de vente limité servi dans l'heure pour **{t.maker.mean():.0%}** des trades "
                  f"(2024-2026 : {b.maker.mean():.0%}) ; écart moyen de prix de sortie (limité − marché) : {(t.sortie / t.marche - 1).mean():+.2%}.")
    md += ["", "| Plateforme (maker/taker) | Sortie | BTC 2018-23 | BTC 2024-26 | ETH 2018-23 | ETH 2024-26 |", "|---|---|---|---|---|---|"]
    for name, (mk, tk) in PLATEFORMES.items():
        for lab in ("au marché", "limitée"):
            cells = []
            for sym, t in res.items():
                if lab == "au marché":
                    r = t.marche / t.entree * (1 - mk) * (1 - tk) - 1
                else:
                    fee_out = t.maker.map({True: mk, False: tk})
                    r = t.sortie / t.entree * (1 - mk) * (1 - fee_out) - 1
                cells += [f"{tot(r[r.index < '2024']):+.0%}", f"{tot(r[r.index >= '2024']):+.0%}"]
            md.append(f"| {name} ({mk:.2%}/{tk:.2%}) | {lab} | " + " | ".join(cells) + " |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_plateformes_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
