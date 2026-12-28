"""Day trading hors crypto — exercice : « momentum intraday » (Gao, Han, Li & Zhou, Journal of Financial Economics 2018) :
le rendement de la première demi-heure (ici, première heure, données Yahoo 1 h) prédit celui de la dernière.
Règle fixée d'avance : à 15 h 30 (New York), acheter si la 1re heure (clôture veille → 10 h 30) est positive, vendre à découvert si négative,
sortir à la clôture (16 h). Coût : 0,02 % par aller-retour (écart d'un ETF très liquide) + 0,05 % de commission. Données : 730 derniers jours (limite Yahoo),
jugé sur la première année puis la seconde. Usage : python3 trading/daytrading/training_momentum_intraday.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import yfinance as yf

COUT = 0.0007


def main() -> None:
    md = ["# Momentum intraday : la 1re heure prédit-elle la dernière demi-heure ? (Yahoo 1 h, 2 ans)", "",
          "| ETF | Jours | Gain moyen par jour (sans frais) | Année 1 (avec frais) | Année 2 (avec frais) | Jours gagnants |", "|---|---|---|---|---|---|"]
    for tk in ("SPY", "QQQ", "IWM", "DIA"):
        h = yf.download(tk, period="730d", interval="1h", progress=False, auto_adjust=True)
        if isinstance(h.columns, pd.MultiIndex):
            h.columns = h.columns.get_level_values(0)
        h.index = h.index.tz_convert("America/New_York")
        rows = []
        prev_close = None
        for d, g in h.groupby(h.index.date):
            first = g[g.index.hour == 9]
            last = g[(g.index.hour == 15) & (g.index.minute == 30)]
            if prev_close is not None and len(first) and len(last):
                r1 = first.Close.iloc[0] / prev_close - 1
                rl = last.Close.iloc[0] / last.Open.iloc[0] - 1
                rows.append((pd.Timestamp(d), (1 if r1 > 0 else -1) * rl))
            prev_close = g.Close.iloc[-1]
        r = pd.Series(dict(rows))
        mid = r.index[0] + (r.index[-1] - r.index[0]) / 2
        a, b = r[r.index < mid] - COUT, r[r.index >= mid] - COUT
        md.append(f"| {tk} | {len(r)} | {r.mean():+.3%} | {(1 + a).prod() - 1:+.1%} | {(1 + b).prod() - 1:+.1%} | {(r > 0).mean():.0%} |")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_momentum_intraday_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
