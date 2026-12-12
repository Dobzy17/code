"""Day trading — exercice 1 : (a) certaines heures de la journée sont-elles systématiquement haussières ou baissières pour BTC ?
Réglage sur 2018-2023, jugement sur 2024-2026. (b) Stratégie : être investi seulement pendant les heures « bonnes » de 2018-2023.
(c) Le coût caché : ce que coûtent 5, 20 ou 100 ordres par jour à 0,11 %.
Usage : python3 trading/daytrading/training_heures.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.moteur import FRAIS_BINANCE, DEMI_ECART, backtest, bilan


def main():
    df = bougies("BTCUSDT", "15m", "2018-01-01", "2026-12-11")
    h = df.resample("1h").agg({"open": "first", "close": "last"}).dropna()
    h["r"] = h.close / h.open - 1
    h["heure"] = h.index.hour
    train, test = h[:"2023"], h["2024":]
    a, b = train.groupby("heure").r.mean() * 1e4, test.groupby("heure").r.mean() * 1e4
    corr = a.corr(b)
    md = ["# Day trading — les heures de la journée sur BTC (heure UTC)", "",
          f"Corrélation entre le rendement moyen de chaque heure en 2018-2023 et en 2024-2026 : **{corr:+.2f}** "
          "(proche de 0 = l'effet ne se répète pas).", "",
          "| Heure UTC | 2018-2023 (pb/heure) | 2024-2026 (pb/heure) |", "|---|---|---|"]
    md += [f"| {hr:02d}h | {a[hr]:+.1f} | {b[hr]:+.1f} |" for hr in range(24)]
    good = a[a > 0].index
    m = df.copy()
    dec = pd.Series(m.index.hour.isin(good).astype(float), index=m.index)
    res = {"Toujours investi (BTC gardé)": backtest(m, pd.Series(1.0, index=m.index)),
           f"Investi seulement aux {len(good)} « bonnes » heures de 2018-2023": backtest(m, dec)}
    md += ["", "| Stratégie (15 min, frais 0,11 % par ordre) | 2024-2026 rendement/an | Perte max | Ordres |", "|---|---|---|---|"]
    for name, r in res.items():
        x = bilan(r["2024":], 35040)
        md.append(f"| {name} | {x['rendement_annuel']:+.1%} | {x['perte_max']:.0%} | {x['ordres']} |")
    cost = FRAIS_BINANCE + DEMI_ECART
    md += ["", "## Le coût caché du day trading (0,11 % par ordre)", "", "| Ordres par jour | Coût par an (en % du capital, sans intérêts composés) |", "|---|---|"]
    md += [f"| {n} | {n * cost * 365:.0%} |" for n in (2, 5, 20, 100)]
    md.append("\nAvec 20 ordres par jour, il faut gagner plus de 800 % par an AVANT frais juste pour ne pas perdre.")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_heures_results.md").write_text(out)
    print("\n".join(md[:4] + md[-14:]))


if __name__ == "__main__":
    main()
