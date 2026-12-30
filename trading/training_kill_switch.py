"""Crypto / risque : le coupe-circuit à −35 % (recul du portefeuille complet depuis son plus haut) est-il bien placé ?
(1) Historique 2018-2026 du portefeuille du robot (70 % ACWI + 30 % crypto avec tendance) : pire recul.
(2) Krach de type 2008 : ACWI 2007-2009, crypto supposée en cash (la règle sort dans les longues baisses).
(3) 2 000 périodes de 3 ans tirées par blocs de 30 jours dans l'historique 2018-2026 : probabilité de toucher −25 / −30 / −35 / −40 %.
Rappel : le coupe-circuit ne VEND rien ; il arrête les nouveaux ordres et demande une décision humaine.
Usage : python3 trading/training_kill_switch.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np

import backtest as bt
import strategies as st
from data import clean_spikes, load_prices
from research import daily

rng = np.random.default_rng(11)


def main():
    raw, _ = clean_spikes(load_prices(["ACWI", "BTC-USD", "ETH-USD"], start="2008-01-01"))
    p = daily(raw.dropna(subset=["BTC-USD", "ETH-USD"])).loc["2017-11-09":].dropna()
    w = st.trend_band(p[["BTC-USD", "ETH-USD"]], 150, 0.03) * 0.30
    w["ACWI"] = 0.70
    eq = bt.run(p, w[p.columns], cost_bps=25)["2018-07-01":]
    hist_dd = bt.metrics(eq / eq.iloc[0])["perte_max"]
    a = raw["ACWI"].dropna().loc["2008-03-28":"2009-12-31"]
    crash = (0.70 * (a / a.iloc[0]) + 0.30)            # crypto en cash pendant le krach
    crash_dd = (crash / crash.cummax() - 1).min()
    r = eq.pct_change().dropna().values
    hits = {t: 0 for t in (-0.25, -0.30, -0.35, -0.40)}
    for _ in range(2000):
        starts = rng.integers(0, len(r) - 30, 37)
        path = np.cumprod(1 + np.concatenate([r[s:s + 30] for s in starts])[:1095])
        dd = (path / np.maximum.accumulate(path) - 1).min()
        for t in hits:
            hits[t] += dd <= t
    md = ["# Le coupe-circuit est-il bien placé ?", "",
          f"- Pire recul historique du portefeuille du robot (2018-07 → aujourd'hui) : **{hist_dd:.0%}**.",
          f"- Krach de type 2008 (ACWI 2008-2009, crypto en cash) : **{crash_dd:.0%}**.", "",
          "| Seuil | Probabilité de l'atteindre sur 3 ans (2 000 tirages, marché « normal » 2018-2026) |", "|---|---|"]
    md += [f"| {t:.0%} | {n / 2000:.0%} |" for t, n in hits.items()]
    md += ["", "_Un seuil trop proche s'arrête « pour rien » dans un marché normal ; trop loin, il ne sert plus. Le coupe-circuit ne vend rien : "
           "il fige le robot et demande une décision à froid._"]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_kill_switch_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
