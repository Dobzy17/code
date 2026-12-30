"""Day trading — exercice sur la stratégie fictive figée le 28/12 (rebond 6 % sous le plus haut de la dernière heure, BTC/ETH, coûts Revolut X) :
1. Fragilité des mèches : combien de MINUTES le prix reste 0,2 % sous la limite (bougies de 1 min, 2024-2026), et résultat sans les exécutions d'une minute.
2. Fenêtre : plus haut des 2, 4 (figée) ou 8 dernières bougies (30 min / 1 h / 2 h), seuil −6 % fixe.
3. Ce que rapporteraient 500 € (250 € BTC + 250 € ETH) par année, comparé à la règle à −4 % (leçon 152).
Usage : python3 trading/daytrading/training_plushaut_minutes_500.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_plushaut_fictif import simulate
from daytrading.training_rebond_seuils import minutes_below
from daytrading.training_rebond_seuils_revolut import sim


def main() -> None:
    md = ["# Rebond sous le plus haut de l'heure : mèches, fenêtre, 500 € par an", "", "## 1. Durée sous la limite (2024-2026)", ""]
    data, ans = {}, {}
    for s in ("BTCUSDT", "ETHUSDT"):
        df = bougies(s, "15m", "2018-01-01", "2026-12-24")
        data[s] = df
        t = pd.DataFrame(simulate(df))
        ans[s] = t
        b = t[t.achat >= "2024-01-01"].copy()
        b["minutes"] = [minutes_below(s, ts, p) for ts, p in zip(b.achat, b.prix_achat)]
        one = b[b.minutes <= 1]
        tot = lambda x: (1 + x).prod() - 1
        md.append(f"- {s[:3]} : {len(b)} exécutions ; médiane **{b.minutes.median():.0f} min** sous la limite ; une seule minute : {len(one)} ({len(one) / max(len(b), 1):.0%}) ; "
                  f"résultat {tot(b.rendement):+.0%}, sans les exécutions d'une minute {tot(b[b.minutes > 1].rendement):+.0%}.")
    md += ["", "## 2. Fenêtre du plus haut (seuil −6 %)", "", "| Actif | Fenêtre | 2018-2023 (trades) | 2024-2026 (trades) |", "|---|---|---|---|"]
    for s, df in data.items():
        for w, lab in ((2, "30 min"), (4, "1 h (figée)"), (8, "2 h")):
            r = sim(df, 0.06, w)
            a, b = r[r.index < "2024"], r[r.index >= "2024"]
            md.append(f"| {s[:3]} | {lab} | {(1 + a).prod() - 1:+.0%} ({len(a)}) | {(1 + b).prod() - 1:+.0%} ({len(b)}) |")
    md += ["", "## 3. 500 € (250 € BTC + 250 € ETH), gains réinvestis dans l'année", "", "| Année | Trades | Gain (€) | Règle −4 % (leçon 152) |", "|---|---|---|---|"]
    ref = {2018: 122, 2019: -86, 2020: 140, 2021: 258, 2022: 21, 2023: 12, 2024: 86, 2025: 33, 2026: 30}
    tous = pd.concat([ans[s].assign(actif=s[:3]) for s in ans])
    tous["annee"] = tous.achat.dt.year
    v = {}
    for y, g in tous.groupby("annee"):
        gain = sum(250 * ((1 + g[g.actif == a].rendement).prod() - 1) for a in ("BTC", "ETH"))
        v[y] = gain
        md.append(f"| {y} | {len(g)} | {gain:+.0f} | {ref.get(y, 0):+d} |")
    v = pd.Series(v)
    md.append(f"\nMédiane {v.median():+.0f} €/an ; pire année {v.min():+.0f} € ({v.idxmin()}) ; années perdantes {(v < 0).sum()}/{len(v)} ; moyenne 2024-2026 {v[v.index >= 2024].mean():+.0f} €/an.")
    w = tous.sort_values("rendement").head(3)
    md.append("Pires trades : " + ", ".join(f"{r.actif} {r.achat:%d/%m/%Y} {r.rendement:+.1%}" for r in w.itertuples()) + ".")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_plushaut_minutes_500_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
