"""Exercice : faire tourner le PILOTE AUTOMATIQUE (live/revolutx_auto, mode proposition, aucun ordre) sur tout l'historique de bougies de 15 min
de Revolut X disponible (cache), passage par passage comme en vrai, et comparer ses achats à la règle figée rejouée sur Binance aux mêmes dates.
Sert de test de bout en bout du programme avant son installation. Usage : python3 trading/daytrading/training_pilote_rejeu.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import pandas as pd

from daytrading.donnees import bougies
from daytrading.rebond_plushaut_fictif import simulate
from daytrading.revolutx_bougies import bougies_revolutx
from live.revolutx_auto import bot, config as C

M = 15 * 60_000


class ApiHistorique:
    def __init__(self, data):
        self.data = data
        self.t = 0

    def bougies(self, paire, debut, fin):
        d = self.data[paire]
        return [{"start": int(ts.timestamp() * 1000), **r} for ts, r in d[(d.index >= pd.Timestamp(debut, unit="ms")) & (d.index < pd.Timestamp(fin, unit="ms"))].iterrows()]

    def carnet(self, paire):
        return {"asks": [{"price": 100.02}], "bids": [{"price": 99.98}]}


def main() -> None:
    data = {p: bougies_revolutx(p, 15, 1)[["open", "high", "low", "close"]] for p in C.PAIRES}
    debut, fin = max(d.index.min() for d in data.values()), min(d.index.max() for d in data.values())
    api = ApiHistorique(data)
    horloge = {"v": 0}
    pil = bot.Pilote(api, horloge=lambda: horloge["v"])
    t = int(debut.timestamp() * 1000) + 6 * M
    while t <= int(fin.timestamp() * 1000):
        horloge["v"] = t + 20_000
        pil.passage()
        t += M
    md = [f"# Pilote automatique rejoué sur les bougies de Revolut X ({debut:%d/%m} → {fin:%d/%m/%Y}), mode proposition", "",
          "| Paire | Achats du pilote | Achats de la règle figée sur Binance (hors week-end) | Identiques |", "|---|---|---|---|"]
    for p in C.PAIRES:
        a = {j["heure"] for j in pil.journal if j["paire"] == p and j["action"] == "ACHAT SERVI"}
        bn = bougies(p.replace("-EUR", "USDT"), "15m", str(debut.date()), str(fin.date()))
        ref = {(r["achat"] + pd.Timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M") for r in simulate(bn) if r["achat"].weekday() < 5}
        md.append(f"| {p} | {', '.join(sorted(a)) or 'aucun'} | {', '.join(sorted(ref)) or 'aucun'} | {len(a & ref)}/{max(len(a), len(ref))} |")
    ventes = [j for j in pil.journal if j["action"] == "VENTE"]
    md.append(f"\nVentes : {len(ventes)}, gain total {sum(j['gain_eur'] for j in ventes):+.2f} € ; erreurs {sum(j['action'] == 'ERREUR' for j in pil.journal)} ; "
              f"arrêt : {pil.etat['arret'] or 'aucun'} ; capital final {pil.capital():.2f} €. (Heure = passage où l'achat est constaté, 15 min après la bougie d'achat.)")
    out = "\n".join(md) + "\n"
    (Path(__file__).parent / "training_pilote_rejeu_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
