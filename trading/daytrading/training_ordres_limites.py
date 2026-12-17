"""Day trading — exercice : ordres LIMITÉS simulés honnêtement (on achète à un prix fixé à l'avance au lieu d'acheter « au marché » dans la panique).
Règle d'exécution prudente : un ordre d'achat à un prix L n'est exécuté que si le plus bas de la bougie suivante passe STRICTEMENT sous L
(toucher L ne suffit pas : d'autres ordres passent avant). Prix d'exécution = L, sans glissement. Sortie au marché (frais taker + 0,01 %).
Frais « maker » testés : 0,10 % (Binance palier de base : même tarif que taker), 0,075 % (avec réduction BNB), 0,02 % (gros volumes, irréaliste ici).
1. Rebond après chute : à chaque clôture de 15 min, ordre d'achat 3 % sous la clôture, valable pour la bougie suivante ; revente 2 h après l'exécution.
2. Retour au VWAP : ordre d'achat au seuil VWAP − 2 écarts-types calculé à la clôture, valable pour la bougie suivante ; sortie au retour au VWAP ou en fin de journée.
Usage : python3 trading/daytrading/training_ordres_limites.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import numpy as np
import pandas as pd

from daytrading.donnees import bougies
from daytrading.moteur import FRAIS_BINANCE

TAKER_EXIT = FRAIS_BINANCE + 0.0001


def simulate(df: pd.DataFrame, limit_price: np.ndarray, exit_rule, maker: float) -> pd.Series:
    """limit_price[i] = prix d'achat visé (calculé à la clôture de i), valable pour la bougie i+1 ; NaN = pas d'ordre."""
    lo, opn, close = df.low.values, df.open.values, df.close.values
    trades, i, n = [], 0, len(df)
    while i < n - 2:
        L = limit_price[i]
        if not np.isnan(L) and lo[i + 1] < L:
            entry_i, entry = i + 1, min(L, opn[i + 1])        # si l'ouverture est déjà sous L, on est exécuté à l'ouverture
            j = exit_rule(entry_i, entry)                      # indice de la bougie dont la clôture déclenche la sortie
            if j + 1 >= n:
                break
            exit_px = opn[j + 1]
            trades.append((df.index[entry_i], (exit_px / entry) * (1 - maker) * (1 - TAKER_EXIT) - 1))
            i = j + 1
        else:
            i += 1
    return pd.Series(dict(trades))


def main():
    md = ["# Ordres limités simulés honnêtement (exécution seulement si le prix passe SOUS la limite)", ""]
    for sym in ("BTCUSDT", "ETHUSDT"):
        df = bougies(sym, "15m", "2018-01-01", "2026-12-16")
        close = df.close.values
        # 1. rebond : limite 3 % sous la clôture, sortie 8 bougies (2 h) après l'entrée
        reb_lim = close * 0.97
        reb_exit = lambda e_i, e: min(e_i + 7, len(df) - 2)
        # 2. VWAP
        day = df.index.normalize()
        tp = (df.high + df.low + df.close) / 3
        vwap = ((tp * df.volume).groupby(day).cumsum() / df.volume.groupby(day).cumsum()).values
        n_in = (df.groupby(day).cumcount() + 1).values
        sig = (df.close.pct_change().rolling(384).std().values * np.sqrt(n_in + 1) * vwap)
        last_bar = (df.index.to_series().groupby(day).transform("max") == df.index.to_series()).values
        vw_lim = np.where(last_bar, np.nan, vwap - 2 * sig)

        def vw_exit(e_i, e):
            j = e_i
            while j < len(df) - 2 and close[j] < vwap[j] and not last_bar[j]:
                j += 1
            return j

        md += [f"## {sym[:3]}", "", "| Stratégie | Frais maker | Trades 2018-2023 | Total 2018-2023 | Trades 2024-2026 | Total 2024-2026 | Gain moyen / trade |",
               "|---|---|---|---|---|---|---|"]
        for name, lim, rule in (("Rebond (limite −3 %, 2 h)", reb_lim, reb_exit), ("Retour au VWAP (limite au seuil −2σ)", vw_lim, vw_exit)):
            for maker in (0.001, 0.00075, 0.0002):
                t = simulate(df, lim, rule, maker)
                a, b = t[:"2023"], t["2024":]
                md.append(f"| {name} | {maker * 100:.3g} % | {len(a)} | {(1 + a).prod() - 1:+.1%} | {len(b)} | {(1 + b).prod() - 1:+.1%} | {t.mean():+.2%} |")
        md.append("")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_ordres_limites_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
