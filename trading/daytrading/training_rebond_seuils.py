"""Day trading — exercice : rebond en ordre limité (leçon 120), année par année, sensibilité au seuil (−3,5 / −4 / −5 / −6 %),
et vérification avec les bougies de 1 min : combien de MINUTES le prix reste-t-il vraiment sous la limite ?
(Si la mèche ne passe sous la limite qu'une poignée de secondes, un vrai ordre aurait souvent été servi après d'autres, ou pas du tout.)
Mêmes règles que rebond_fictif.py (pénétration 0,2 %, sortie 2 h, frais maker 0,10 % / sortie 0,11 %), seul le seuil varie.
Réglage 2018-2023, jugement 2024-2026. Usage : python3 trading/daytrading/training_rebond_seuils.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import _fetch, bougies

PEN, HOLD, MAKER, EXIT = 0.002, 8, 0.001, 0.0011


def simulate(df: pd.DataFrame, drop: float) -> pd.DataFrame:
    lo, opn, close = df.low.values, df.open.values, df.close.values
    rows, i, n = [], 0, len(df)
    while i < n - HOLD - 1:
        limit = close[i] * (1 - drop)
        if lo[i + 1] < limit * (1 - PEN):
            entry, j = min(limit, opn[i + 1]), i + 1 + HOLD
            rows.append({"t": df.index[i + 1], "limite": limit, "ouverture_sous": opn[i + 1] <= limit,
                         "net": opn[j] / entry * (1 - MAKER) * (1 - EXIT) - 1})
            i = j
        else:
            i += 1
    return pd.DataFrame(rows).set_index("t") if rows else pd.DataFrame(columns=["limite", "ouverture_sous", "net"])


def minutes_below(symbol: str, t: pd.Timestamp, limit: float) -> int:
    """Nombre de bougies de 1 min (dans la bougie de 15 min d'exécution) dont le plus bas passe 0,2 % sous la limite."""
    a = int(t.timestamp() * 1000)
    rows = _fetch(symbol, "1m", a, a + 15 * 60_000 - 1)
    return sum(float(r[3]) < limit * (1 - PEN) for r in rows)


def tot(s: pd.Series) -> float:
    return (1 + s).prod() - 1


def main() -> None:
    md = ["# Rebond en ordre limité : années, seuils et durée sous la limite", ""]
    md += ["## Sensibilité au seuil (résultat total, trades)", "",
           "| Actif | Seuil | 2018-2023 | 2024-2026 | Trades 18-23 / 24-26 | Gain moyen 24-26 |", "|---|---|---|---|---|---|"]
    keep = {}
    for sym in ("BTCUSDT", "ETHUSDT"):
        df = bougies(sym, "15m", "2018-01-01", "2026-12-17")
        for drop in (0.035, 0.04, 0.05, 0.06):
            t = simulate(df, drop)
            a, b = t[t.index < "2024-01-01"], t[t.index >= "2024-01-01"]
            md.append(f"| {sym[:3]} | −{drop:.1%} | {tot(a.net):+.0%} | {tot(b.net):+.0%} | {len(a)} / {len(b)} | "
                      f"{b.net.mean() if len(b) else 0:+.2%} |")
            if drop == 0.04:
                keep[sym] = t
    md += ["", "## Seuil −4 % année par année", "", "| Année | BTC trades | BTC | ETH trades | ETH |", "|---|---|---|---|---|"]
    years = sorted(set(keep["BTCUSDT"].index.year) | set(keep["ETHUSDT"].index.year))
    for y in years:
        cells = []
        for sym in ("BTCUSDT", "ETHUSDT"):
            g = keep[sym][keep[sym].index.year == y]
            cells += [str(len(g)), f"{tot(g.net):+.1%}" if len(g) else "—"]
        md.append(f"| {y} | " + " | ".join(cells) + " |")
    md += ["", "## Durée réelle sous la limite (bougies de 1 min, seuil −4 %, 2024-2026)", ""]
    for sym in ("BTCUSDT", "ETHUSDT"):
        t = keep[sym][keep[sym].index >= "2024-01-01"].copy()
        t["minutes"] = [minutes_below(sym, ts, lim) for ts, lim in zip(t.index, t.limite)]
        one = t[t.minutes <= 1]
        md.append(f"- {sym[:3]} : {len(t)} exécutions ; minutes passées 0,2 % sous la limite : médiane **{t.minutes.median():.0f}**, "
                  f"min {t.minutes.min()} ; ouverture déjà sous la limite : {t.ouverture_sous.sum()} ; "
                  f"exécutions sur 1 seule minute : {len(one)} (résultat de ces trades : {tot(one.net):+.1%}) ; "
                  f"résultat sans elles : {tot(t[t.minutes > 1].net):+.1%} (contre {tot(t.net):+.1%} avec).")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_seuils_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
