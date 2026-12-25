"""Day trading — exercice : résultat attendu du rebond figé (−4 %, 15 min, 2 h) en ARGENT RÉEL sur Revolut X avec 500 € (250 € BTC, 250 € ETH).
Coûts : achat en ordre limité (0 % de frais, pas d'écart payé), revente au marché 0,09 % + moitié de l'écart mesuré (0,03 %).
Les prix sont ceux de Binance en USDT : les gains sont des rapports de prix, la conversion EUR/USD pendant 2 h est négligeable.
Usage : python3 trading/daytrading/training_rebond_500eur.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_fictif import simulate

COUT_SORTIE = 0.0009 + 0.0003


def main() -> None:
    parts = []
    for s in ("BTCUSDT", "ETHUSDT"):
        t = pd.DataFrame(simulate(bougies(s, "15m", "2018-01-01", "2026-12-24")))
        t["r"] = t.prix_vente / t.prix_achat * (1 - COUT_SORTIE) - 1
        t["actif"], t["annee"] = s[:3], t.achat.dt.year
        parts.append(t)
    t = pd.concat(parts)
    md = ["# Rebond figé en argent réel sur Revolut X : 500 € (250 € BTC + 250 € ETH), gains réinvestis dans l'année", "",
          "| Année | Trades BTC | Trades ETH | Gain BTC (€) | Gain ETH (€) | Total (€) | En % |", "|---|---|---|---|---|---|---|"]
    tot = []
    for y, g in t.groupby("annee"):
        gb = 250 * ((1 + g[g.actif == "BTC"].r).prod() - 1)
        ge = 250 * ((1 + g[g.actif == "ETH"].r).prod() - 1)
        tot.append((y, gb + ge))
        md.append(f"| {y} | {(g.actif == 'BTC').sum()} | {(g.actif == 'ETH').sum()} | {gb:+.0f} | {ge:+.0f} | {gb + ge:+.0f} | {(gb + ge) / 500:+.1%} |")
    v = pd.Series(dict(tot))
    md.append(f"\nMédiane annuelle : {v.median():+.0f} € ; pire année : {v.min():+.0f} € ({v.idxmin()}) ; années perdantes : {(v < 0).sum()} sur {len(v)}. "
              f"Moyenne 2024-2026 : {v[v.index >= 2024].mean():+.0f} €/an.")
    worst = t.sort_values("r").head(3)
    md.append("Pires trades : " + ", ".join(f"{r.actif} {r.achat:%d/%m/%Y} {r.r:+.1%}" for r in worst.itertuples()) + ".")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_rebond_500eur_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
