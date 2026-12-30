"""Day trading — exercice : attraper les actions qui « montent de fou » dans la journée (demande de l'utilisateur, 18/12/2026).
Univers : ~5 600 actions US cotées (Nasdaq + NYSE), bougies journalières Yahoo 2016-2026. Filtres connus AVANT l'entrée :
cours de la veille ≥ 5 $, volume moyen en dollars des 20 séances précédentes ≥ 10 M$ (sinon on ne peut pas vraiment trader).
Stratégies (aucune donnée du futur) :
  A. « Gap and go » : l'action ouvre ≥ g % au-dessus de la clôture de la veille → achat à l'OUVERTURE, revente à la CLÔTURE du même jour.
  B. Le contraire (vente à découvert du gap) : vente à l'ouverture, rachat à la clôture.
  C. « Lendemain de grosse hausse » : l'action a clôturé ≥ +20 % → achat à l'ouverture du lendemain, revente à la clôture du lendemain (ou 5 séances plus tard).
Coût aller-retour : 0,30 % (commission + écart achat/vente), test de sévérité à 0,60 %. Portefeuille : chaque jour le capital est partagé
entre au plus 10 signaux (les plus gros gaps), le reste en cash. Réglage 2016-2021, jugement 2022-2026.
ATTENTION : biais du survivant (actions qui ont fait faillite absentes) → les résultats d'achat sont OPTIMISTES.
Usage : python3 trading/daytrading/training_grosses_hausses.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import numpy as np
import pandas as pd

from daytrading.univers_actions import journalier

COST, COST_SEVERE, MAXPOS = 0.003, 0.006, 10


def tradable(c: pd.DataFrame, v: pd.DataFrame) -> pd.DataFrame:
    dv = (c * v).rolling(20).mean().shift(1)
    return (c.shift(1) >= 5) & (dv >= 10e6)


def portfolio(ret: pd.DataFrame, rank: pd.DataFrame, mask: pd.DataFrame, cost: float) -> pd.Series:
    """Rendement quotidien : moyenne des (au plus MAXPOS) trades du jour, chacun pesant 1/MAXPOS du capital."""
    r = ret.where(mask)
    rk = rank.where(mask).rank(axis=1, ascending=False)
    r = r.where(rk <= MAXPOS) - cost
    return (r.sum(axis=1) / MAXPOS).fillna(0)


def stats(s: pd.Series) -> str:
    cap = (1 + s).cumprod()
    yrs = len(s) / 252
    return f"{cap.iloc[-1] ** (1 / yrs) - 1:+.0%}/an (pire baisse {(cap / cap.cummax() - 1).min():.0%})"


def trades_stats(ret: pd.DataFrame, mask: pd.DataFrame, cost: float) -> str:
    x = ret.where(mask).stack().dropna() - cost
    return f"{len(x)} trades, moyenne {x.mean():+.2%}, médiane {x.median():+.2%}, gagnants {(x > 0).mean():.0%}"


def spy() -> pd.Series:
    import yfinance as yf
    d = yf.download("SPY", start="2022-01-01", end="2026-12-31", auto_adjust=True, progress=False)["Close"]
    return d.squeeze().pct_change().fillna(0)


def main() -> None:
    o, h, l, c, v = journalier()
    ok = tradable(c, v)
    prev = c.shift(1)
    gap = o / prev - 1
    sane = (o <= h * 1.001) & (o >= l * 0.999) & (gap < 3)          # données cohérentes, pas de faux gap > +300 % (regroupement d'actions)
    intraday = c / o - 1
    md = ["# Attraper les actions qui montent fort dans la journée (≈ 5 600 actions US, 2016-2026)", "",
          "Coût aller-retour 0,30 % (sévérité : 0,60 %). Au plus 10 positions par jour. Biais du survivant : résultats d'ACHAT optimistes.", "",
          "## A. Achat à l'ouverture des actions qui ouvrent en forte hausse, revente à la clôture", "",
          "| Gap à l'ouverture | 2016-2021 | 2022-2026 | 2022-2026 à 0,60 % | Trades 2022-2026 |", "|---|---|---|---|---|"]
    a, b = slice("2016", "2021"), slice("2022", "2026")
    for g in (0.03, 0.05, 0.10, 0.20):
        m = ok & sane & (gap >= g)
        p, ps = portfolio(intraday, gap, m, COST), portfolio(intraday, gap, m, COST_SEVERE)
        md.append(f"| ≥ +{g:.0%} | {stats(p[a])} | {stats(p[b])} | {stats(ps[b])} | {trades_stats(intraday[b], m[b], COST)} |")
    md += ["", "## B. Le contraire : vendre à découvert à l'ouverture, racheter à la clôture", "",
           "| Gap à l'ouverture | 2016-2021 | 2022-2026 | 2022-2026 à 0,60 % |", "|---|---|---|---|"]
    for g in (0.05, 0.10, 0.20):
        m = ok & sane & (gap >= g)
        md.append(f"| ≥ +{g:.0%} | {stats(portfolio(-intraday, gap, m, COST)[a])} | {stats(portfolio(-intraday, gap, m, COST)[b])} | "
                  f"{stats(portfolio(-intraday, gap, m, COST_SEVERE)[b])} |")
    day_ret = c / prev - 1
    sig = (ok & (day_ret >= 0.20) & (day_ret < 3)).shift(1, fill_value=False)    # hausse ≥ 20 % HIER, connue à l'ouverture
    next_day = c / o - 1
    five = c.shift(-4) / o - 1                                                       # achat à l'ouverture, revente à la clôture 5 séances après
    md += ["", "## C. Acheter le lendemain d'une hausse ≥ +20 %", "",
           f"- Revente le jour même : 2016-2021 {stats(portfolio(next_day, day_ret.shift(1), sig, COST)[a])} ; "
           f"2022-2026 {stats(portfolio(next_day, day_ret.shift(1), sig, COST)[b])} ; {trades_stats(next_day[b], sig[b], COST)}.",
           f"- Le contraire (vente à découvert) le jour même : 2022-2026 {stats(portfolio(-next_day, day_ret.shift(1), sig, COST)[b])}.",
           f"- Revente 5 séances plus tard : {trades_stats(five[b], sig[b], COST)}.",
           "", f"Référence : S&P 500 (SPY) gardé 2022-2026 : {stats(spy())}."]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_grosses_hausses_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
