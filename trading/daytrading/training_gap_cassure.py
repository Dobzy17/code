"""Day trading — exercice : actions US qui ouvrent en forte hausse (leçon 132), mais achat SEULEMENT si le cours casse le plus haut de la 1re heure.
Méthode des day traders « momentum » : on laisse passer la 1re heure (souvent la retombée), on n'achète que la confirmation.
- Repérage (journalier, connu à l'ouverture) : gap ≥ g % ; cours de la veille ≥ 5 $ ; volume moyen 20 j ≥ 10 M$ (cache de training_grosses_hausses).
- Bougies d'1 h Yahoo (2 ans max) : H1 = plus haut de la bougie 9 h 30-10 h 30. Ordre d'achat « stop » à H1 × 1,002 ; exécuté à max(stop, ouverture de la bougie)
  dès qu'une bougie suivante dépasse le stop. Revente à la clôture du jour. Variante : stop de protection au plus bas de la 1re heure
  (prix de sortie = ce plus bas, ou l'ouverture si elle est déjà dessous ; si la bougie touche les deux, on suppose le pire : la perte).
- Coût aller-retour 0,30 % (sévérité 0,60 %). 1re moitié de la période pour régler g, 2e moitié pour juger.
Biais du survivant : faillites absentes → résultats optimistes. Usage : python3 trading/daytrading/training_gap_cassure.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import numpy as np
import pandas as pd
import yfinance as yf

from daytrading.univers_actions import journalier

CACHE = Path(__file__).parent / "cache" / "gaps_1h.pkl"   # cache local écrit par ce script uniquement (jamais un fichier reçu) : pickle sans risque
COST, SEVERE, STOP_UP = 0.003, 0.006, 0.002


def events(g_min: float = 0.05) -> pd.DataFrame:
    o, h, l, c, v = journalier()
    dv = (c * v).rolling(20).mean().shift(1)
    gap = o / c.shift(1) - 1
    m = (c.shift(1) >= 5) & (dv >= 10e6) & (gap >= g_min) & (gap < 3) & (o <= h * 1.001)
    start = c.index[-1] - pd.Timedelta(days=720)
    ev = gap.where(m).loc[start:].stack().dropna()
    return ev.rename("gap").reset_index().rename(columns={"level_0": "jour", "Date": "jour", "level_1": "ticker", "Ticker": "ticker"})


def hourly(tickers: list[str]) -> dict[str, pd.DataFrame]:
    if CACHE.exists():
        got = pd.read_pickle(CACHE)
        if set(tickers) <= set(got.get("_demandes", [])):           # tickers déjà demandés (certains n'ont pas de données d'1 h : normal)
            return got
    out = {}
    for i in range(0, len(tickers), 50):
        d = yf.download(tickers[i:i + 50], period="730d", interval="1h", auto_adjust=True, progress=False, group_by="ticker")
        for t in tickers[i:i + 50]:
            try:
                x = d[t].dropna(how="all")
                if len(x):
                    x.index = x.index.tz_convert("America/New_York")
                    out[t] = x.rename(columns=str.lower)
            except KeyError:
                pass
        print(f"{min(i + 50, len(tickers))}/{len(tickers)}", flush=True)
    out["_demandes"] = list(tickers)
    pd.to_pickle(out, CACHE)
    return out


def trade(day: pd.DataFrame, with_stop: bool) -> float | None:
    """day : bougies d'1 h d'une séance (9 h 30, 10 h 30, ...). Rendement brut, ou None si pas d'achat."""
    if len(day) < 3 or day.index[0].strftime("%H:%M") != "09:30":
        return None
    h1, l1 = day.high.iloc[0], day.low.iloc[0]
    stop = h1 * (1 + STOP_UP)
    for k in range(1, len(day)):
        b = day.iloc[k]
        if b.high > stop:
            entry = max(stop, b.open)
            if with_stop:
                if b.low < l1:                                           # touche aussi le stop de protection dans la même heure : le pire
                    return l1 / entry - 1
                for j in range(k + 1, len(day)):
                    bj = day.iloc[j]
                    if bj.low < l1:
                        return min(l1, bj.open) / entry - 1
            return day.close.iloc[-1] / entry - 1
    return None


def tot_stats(r: pd.Series, cost: float) -> str:
    x = r.dropna() - cost
    if x.empty:
        return "aucun trade"
    return f"{len(x)} trades, moyenne {x.mean():+.2%}, médiane {x.median():+.2%}, gagnants {(x > 0).mean():.0%}"


def main() -> None:
    ev = events()
    hh = hourly(sorted(ev.ticker.unique()))
    rows = []
    for _, e in ev.iterrows():
        x = hh.get(e.ticker)
        if x is None:
            continue
        day = x[x.index.date == pd.Timestamp(e.jour).date()]
        rows.append({"jour": pd.Timestamp(e.jour), "gap": e.gap, "sans_stop": trade(day, False), "avec_stop": trade(day, True),
                     "ouverture_cloture": day.close.iloc[-1] / day.open.iloc[0] - 1 if len(day) else np.nan})
    t = pd.DataFrame(rows)
    mid = t.jour.min() + (t.jour.max() - t.jour.min()) / 2
    md = ["# Actions en forte hausse à l'ouverture : achat sur cassure du plus haut de la 1re heure (bougies d'1 h, 2 ans)", "",
          f"{len(t)} séances de gap repérées (gap ≥ 5 %, cours ≥ 5 $, volume ≥ 10 M$/jour). 1re moitié = réglage, 2e moitié = jugement (après le {mid.date()}).", "",
          "| Gap | Période | Achat à l'ouverture (référence) | Cassure, revente à la clôture | Cassure + stop au plus bas de la 1re heure |", "|---|---|---|---|---|"]
    for g in (0.05, 0.10, 0.20):
        for lab, part in (("réglage", t[(t.jour < mid)]), ("JUGEMENT", t[(t.jour >= mid)])):
            p = part[part.gap >= g]
            md.append(f"| ≥ +{g:.0%} | {lab} | {tot_stats(p.ouverture_cloture, COST)} | {tot_stats(p.sans_stop, COST)} | {tot_stats(p.avec_stop, COST)} |")
    p = t[(t.jour >= mid)]
    md += ["", f"Sévérité (coût 0,60 %), jugement, gap ≥ 5 % : cassure {tot_stats(p.sans_stop, SEVERE)} ; avec stop {tot_stats(p.avec_stop, SEVERE)}."]
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_gap_cassure_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
