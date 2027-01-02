"""Comparer le journal du pilote (mode proposition, sur la machine de l'utilisateur) au rejeu de la même règle sur les bougies de Revolut X.
Sert pendant les 2 semaines de mode proposition : mêmes achats ? mêmes ventes ? erreurs ? passages manqués ?
Usage (depuis trading/) : python3 -m live.revolutx_auto.comparer chemin/vers/journal.csv
"""
from __future__ import annotations

import json
import sys

import pandas as pd

from daytrading.revolutx_bougies import bougies_revolutx
from daytrading.training_pilote_rejeu import ApiHistorique
from live.revolutx_auto import bot, config as C

M = 15 * 60_000


def lire_journal(chemin: str) -> pd.DataFrame:
    j = pd.read_csv(chemin, sep=";")
    j["heure"] = pd.to_datetime(j.heure)
    j["details"] = j.details.map(json.loads)
    return j


def rejeu(debut: pd.Timestamp, fin: pd.Timestamp) -> list[dict]:
    data = {p: bougies_revolutx(p, 15, 1)[["open", "high", "low", "close"]] for p in C.PAIRES}
    horloge = {"v": 0}
    pil = bot.Pilote(ApiHistorique(data), horloge=lambda: horloge["v"])
    t = int(debut.timestamp() * 1000)
    while t <= int(fin.timestamp() * 1000):
        horloge["v"] = t + 20_000
        pil.passage()
        t += M
    return pil.journal


def comparer(j: pd.DataFrame) -> str:
    debut, fin = j.heure.min().floor("15min"), j.heure.max().floor("15min")
    ref = pd.DataFrame(rejeu(debut - pd.Timedelta(hours=1), fin))
    lignes = [f"# Pilote : journal du {debut:%d/%m %H:%M} au {fin:%d/%m %H:%M} comparé au rejeu", ""]
    for action in ("ACHAT SERVI", "VENTE"):
        a = set(zip(j[j.action == action].paire, j[j.action == action].heure.dt.strftime("%Y-%m-%d %H:%M")))
        b = set(zip(ref[ref.action == action].paire, ref[ref.action == action].heure)) if len(ref) else set()
        lignes.append(f"- {action} : pilote {len(a)}, rejeu {len(b)}, communs {len(a & b)} ; seulement pilote {sorted(a - b)} ; seulement rejeu {sorted(b - a)}")
    lignes.append(f"- Erreurs d'API dans le journal : {(j.action == 'ERREUR').sum()} ; arrêts : {(j.action == 'ARRET').sum()}")
    return "\n".join(lignes) + "\n"


if __name__ == "__main__":
    print(comparer(lire_journal(sys.argv[1])))
