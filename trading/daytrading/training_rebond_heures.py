"""Day trading — exercice : le rebond à −4 % est-il plus rentable à certaines heures (UTC) ? Tranches de 4 h, frais Revolut X (0 % / 0,09 %).
Réglage 2018-2023 : on note les tranches positives ; jugement 2024-2026 : ces tranches restent-elles meilleures ? (la leçon 102 a montré que les « bonnes heures » ne se répètent pas).
Usage : python3 trading/daytrading/training_rebond_heures.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_fictif import simulate


def main() -> None:
    rows = []
    for s in ("BTCUSDT", "ETHUSDT"):
        t = pd.DataFrame(simulate(bougies(s, "15m", "2018-01-01", "2026-12-19")))
        t["r"] = t.prix_vente / t.prix_achat * (1 - 0.0009) - 1
        t["actif"] = s[:3]
        rows.append(t)
    t = pd.concat(rows)
    t["tranche"] = (t.achat.dt.hour // 4) * 4
    t["periode"] = (t.achat >= "2024-01-01").map({False: "2018-2023", True: "2024-2026"})
    g = t.groupby(["tranche", "periode"]).r.agg(["count", "mean"]).unstack()
    md = ["# Rebond à −4 % selon l'heure d'exécution (UTC, BTC+ETH, frais Revolut X)", "",
          "| Tranche UTC | Trades 18-23 | Gain moyen 18-23 | Trades 24-26 | Gain moyen 24-26 |", "|---|---|---|---|---|"]
    for h in sorted(t.tranche.unique()):
        md.append(f"| {h:02d} h – {h + 4:02d} h | {int(g.loc[h, ('count', '2018-2023')])} | {g.loc[h, ('mean', '2018-2023')]:+.2%} | "
                  f"{int(g.loc[h, ('count', '2024-2026')]) if g.loc[h, ('count', '2024-2026')] == g.loc[h, ('count', '2024-2026')] else 0} | "
                  f"{(f"{g.loc[h, ('mean', '2024-2026')]:+.2%}" if g.loc[h, ('mean', '2024-2026')] == g.loc[h, ('mean', '2024-2026')] else "—")} |")
    good = g[g[("mean", "2018-2023")] > g[("mean", "2018-2023")].median()].index
    b = t[t.periode == "2024-2026"]
    md.append(f"\nTranches « bonnes » sur 2018-2023 : {', '.join(f'{h:02d} h' for h in good)}. En 2024-2026 : gain moyen dans ces tranches "
              f"{b[b.tranche.isin(good)].r.mean():+.2%} ({b.tranche.isin(good).sum()} trades) contre {b[~b.tranche.isin(good)].r.mean():+.2%} dans les autres.")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_heures_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
