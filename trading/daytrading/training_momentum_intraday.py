"""Day trading — exercice : momentum intraday (Gao, Han, Li & Zhou 2018, « Market Intraday Momentum », Journal of Financial Economics).
Version BTC, calée sur la séance de New York : r1 = rendement de 16h00 la veille à 10h00 (nuit + première demi-heure) ;
r_fin = rendement de 15h30 à 16h00. Question 1 : r1 annonce-t-il r_fin (même signe plus souvent que le hasard) ?
Stratégie : à la clôture de la bougie de 15h15, prendre position dans le sens de r1 pour la dernière demi-heure (2 ordres par jour de semaine).
Usage : python3 trading/daytrading/training_momentum_intraday.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import numpy as np
import pandas as pd

from daytrading.donnees import bougies
from daytrading.moteur import backtest, bilan


def main():
    df = bougies("BTCUSDT", "15m", "2018-01-01", "2026-12-12")
    ny = df.index.tz_localize("UTC").tz_convert("America/New_York")
    key = pd.Series(ny.hour * 100 + ny.minute, index=df.index)
    day = pd.Series(ny.normalize().tz_localize(None), index=df.index)
    wk = pd.Series(ny.weekday, index=df.index)
    close = df.close
    c1000 = close[key == 945]            # clôture de la bougie 9h45-10h00
    c1530 = close[key == 1515]           # clôture de la bougie 15h15-15h30
    c1600 = close[key == 1545]           # clôture de la bougie 15h45-16h00
    s = lambda x: pd.Series(x.values, index=day[x.index].values)
    a, b, c = s(c1000), s(c1530), s(c1600)
    prev_close = c.shift(1)
    tbl = pd.DataFrame({"r1": a / prev_close - 1, "r_fin": c / b - 1}).dropna()
    tbl = tbl[pd.to_datetime(tbl.index).weekday < 5]
    md = ["# Momentum intraday sur BTC (séance de New York)", "", "| Période | Jours | Même signe (r1, r_fin) | Corrélation |", "|---|---|---|---|"]
    for lab, x in (("2018-2023", tbl[:"2023"]), ("2024-2026", tbl["2024":])):
        md.append(f"| {lab} | {len(x)} | {(np.sign(x.r1) == np.sign(x.r_fin)).mean():.1%} | {x.r1.corr(x.r_fin):+.3f} |")
    # stratégie : position = signe de r1, prise à l'ouverture de la bougie 15h30, fermée à l'ouverture de la bougie 16h00
    sign_by_day = np.sign(tbl.r1)
    dec = pd.Series(0.0, index=df.index)
    mask = (key == 1515) & (wk < 5)
    dec[mask] = day[mask].map(sign_by_day).fillna(0.0).values
    mask2 = (key == 1530) & (wk < 5)
    dec[mask2] = day[mask2].map(sign_by_day).fillna(0.0).values
    for c_, lab in ((0.0, "avant frais"), (0.0011, "après frais (0,11 %)"), (0.0004, "frais « maker » 0,04 %")):
        r = backtest(df, dec, cout=c_)
        x, y = bilan(r[:"2023"], 35040), bilan(r["2024":], 35040)
        md.append(f"\nStratégie {lab} : 2018-2023 {x['rendement_annuel']:+.1%}/an, 2024-2026 {y['rendement_annuel']:+.1%}/an, ordres 2024+ {y['ordres']}.")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_momentum_intraday_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
