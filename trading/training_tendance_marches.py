"""Exercice : suivi de tendance sur TOUS les marchés (actions, indices, or, pétrole, gaz, cuivre, devises, obligations).
Effet le plus documenté hors crypto (« time-series momentum », Moskowitz, Ooi & Pedersen 2012 ; fonds « managed futures ») :
chaque jour, être ACHETEUR d'un marché au-dessus de sa moyenne de N jours, et VENDEUR (à découvert) ou en cash en dessous.
Décision à la clôture, exécution le lendemain (aucune donnée du futur). Coût 0,05 % par changement de position. Poids égaux, rééquilibrés chaque jour.
N réglé sur 2000-2015 parmi 50 / 100 / 150 / 200 jours, jugé sur 2016-2026 (hors échantillon). Usage : python3 trading/training_tendance_marches.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import yfinance as yf

MARKETS = {"S&P 500": "^GSPC", "Nasdaq": "^IXIC", "CAC 40": "^FCHI", "DAX": "^GDAXI", "Nikkei": "^N225", "Hang Seng": "^HSI",
           "Or": "GC=F", "Argent": "SI=F", "Pétrole": "CL=F", "Gaz naturel": "NG=F", "Cuivre": "HG=F",
           "EUR/USD": "EURUSD=X", "USD/JPY": "JPY=X", "GBP/USD": "GBPUSD=X", "Oblig. US 10 ans (taux inversé)": "^TNX"}
COST, NS = 0.0005, (50, 100, 150, 200)


def load() -> pd.DataFrame:
    d = yf.download(list(MARKETS.values()), start="1999-01-01", auto_adjust=True, progress=False)["Close"]
    return d.rename(columns={v: k for k, v in MARKETS.items()})


def returns(px: pd.DataFrame) -> pd.DataFrame:
    r = px.pct_change(fill_method=None)
    bond = "Oblig. US 10 ans (taux inversé)"
    r[bond] = -px[bond].diff() / 100 * 8          # rendement approché d'une obligation à 10 ans (duration ≈ 8) : le taux monte → elle baisse
    return r


def strat(px: pd.DataFrame, r: pd.DataFrame, n: int, short: bool) -> pd.DataFrame:
    sma = px.rolling(n).mean()
    sig = (px > sma).astype(float) - ((px < sma).astype(float) if short else 0)
    if "Oblig. US 10 ans (taux inversé)" in px:
        b = "Oblig. US 10 ans (taux inversé)"         # tendance sur le PRIX de l'obligation = inverse du taux
        sig[b] = (px[b] < sma[b]).astype(float) - ((px[b] > sma[b]).astype(float) if short else 0)
    sig = sig.where(px.notna() & sma.notna())
    pos = sig.shift(1)                               # décision à la clôture, position le lendemain
    return pos * r - pos.diff().abs() * COST


def stats(s: pd.Series) -> str:
    s = s.dropna()
    cap = (1 + s).cumprod()
    yrs = len(s) / 252
    dd = (cap / cap.cummax() - 1).min()
    return f"{cap.iloc[-1] ** (1 / yrs) - 1:+.1%}/an, pire baisse {dd:.0%}"


def main() -> None:
    px = load().ffill(limit=5)
    r = returns(px)
    md = ["# Suivi de tendance sur 15 marchés (hors crypto), 2000-2026", "",
          "Portefeuille à poids égaux entre les marchés disponibles chaque jour. N réglé sur 2000-2015, jugé sur 2016-2026.", ""]
    best = {}
    for short in (False, True):
        lab = "achat ou vente à découvert" if short else "achat ou cash"
        res = {n: strat(px, r, n, short).mean(axis=1) for n in NS}
        n = max(NS, key=lambda k: (1 + res[k][:"2015"]).prod())
        best[short] = (n, res[n])
        md.append(f"- **{lab}** : N retenu = {n} j ; 2000-2015 : {stats(res[n][:'2015'])} ; **2016-2026 : {stats(res[n]['2016':])}** ; "
                  f"2026 : {(1 + res[n]['2026']).prod() - 1:+.1%} ; 3 derniers mois : {(1 + res[n].iloc[-63:]).prod() - 1:+.1%}.")
        md.append("  Autres N sur 2016-2026 : " + ", ".join(f"{k} j {stats(res[k]['2016':])}" for k in NS))
    bh = r.mean(axis=1)
    md.append(f"- Référence, tout acheter et garder (mêmes marchés, poids égaux) : 2016-2026 {stats(bh['2016':])} ; 3 derniers mois {(1 + bh.iloc[-63:]).prod() - 1:+.1%}.")
    eq = r["S&P 500"]
    md.append(f"- S&P 500 gardé : 2016-2026 {stats(eq['2016':])}.")
    n, s = best[True]
    per = strat(px, r, n, True)
    md += ["", f"## Contribution par marché (achat/vente, N = {n} j, 2016-2026, gain total)", ""]
    md += [f"- {m} : {(1 + per[m]['2016':].fillna(0)).prod() - 1:+.0%}" for m in per.columns]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_tendance_marches_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
