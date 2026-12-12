"""Day trading — exercice 2 : cassure de la fourchette d'ouverture (« opening range breakout ») sur BTC, à l'ouverture de Wall Street
(9h30 heure de New York, changements d'heure gérés). Fourchette = plus haut / plus bas des N premières minutes ; ensuite, à la clôture
d'une bougie de 15 min au-dessus du plus haut → achat (sous le plus bas → vente à découvert, variante) ; sortie à 16h00 New York
ou si le prix revient de l'autre côté de la fourchette. Au plus une entrée par jour. Frais 0,11 % par ordre.
Réglage 2018-2023, jugement 2024-2026.
Usage : python3 trading/daytrading/training_orb.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.moteur import backtest, bilan


def orb_decisions(df: pd.DataFrame, range_min: int, allow_short: bool) -> pd.Series:
    ny = df.index.tz_localize("UTC").tz_convert("America/New_York")
    t = ny.hour * 60 + ny.minute
    day = ny.date
    dec = pd.Series(0.0, index=df.index)
    start, end_range, close_t = 9 * 60 + 30, 9 * 60 + 30 + range_min, 16 * 60
    frame = pd.DataFrame({"high": df.high.values, "low": df.low.values, "close": df.close.values, "t": t, "day": day}, index=df.index)
    for d, g in frame.groupby("day"):
        rng = g[(g.t >= start) & (g.t < end_range)]
        if len(rng) < range_min // 15 or pd.Timestamp(d).weekday() >= 5:
            continue
        hi, lo = rng.high.max(), rng.low.min()
        pos, used = 0.0, False
        for ts, row in g[(g.t >= end_range) & (g.t < close_t)].iterrows():
            if pos == 0 and not used:
                if row.close > hi:
                    pos, used = 1.0, True
                elif allow_short and row.close < lo:
                    pos, used = -1.0, True
            elif pos == 1 and row.close < lo or pos == -1 and row.close > hi:
                pos = 0.0
            dec[ts] = pos
        # la dernière bougie avant 16h00 décide 0 : sortie à l'ouverture de la bougie de 16h00
        last = g[g.t < close_t].index
        if len(last):
            dec[last[-1]] = 0.0
    return dec


def main():
    df = bougies("BTCUSDT", "15m", "2018-01-01", "2026-12-11")
    md = ["# Day trading — cassure d'ouverture sur BTC (ouverture de Wall Street)", "",
          "| Fourchette | Vente à découvert | 2018-2023 rendement/an | 2024-2026 rendement/an | Perte max 2024+ | Ordres 2024+ | Temps en position |",
          "|---|---|---|---|---|---|---|"]
    for rm in (15, 30, 60):
        for short in (False, True):
            r = backtest(df, orb_decisions(df, rm, short))
            a, b = bilan(r[:"2023"], 35040), bilan(r["2024":], 35040)
            md.append(f"| {rm} min | {'oui' if short else 'non'} | {a['rendement_annuel']:+.1%} | {b['rendement_annuel']:+.1%} | "
                      f"{b['perte_max']:.0%} | {b['ordres']} | {b['temps_en_position']:.0%} |")
    bh = bilan(backtest(df, pd.Series(1.0, index=df.index))["2024":], 35040)
    md.append(f"| Référence : BTC gardé | — | — | {bh['rendement_annuel']:+.1%} | {bh['perte_max']:.0%} | 0 | 100 % |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_orb_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
