"""Pilote automatique du rebond « plus haut de l'heure » sur Revolut X. Un passage toutes les 15 min, juste après la clôture d'une bougie.

MODE PROPOSITION (par défaut) : aucun appel privé, aucun ordre. Les achats et ventes sont simulés sur les vraies bougies de Revolut X
(achat compté si le plus bas passe 0,2 % sous la limite, comme l'argent fictif) et notés dans le journal.
MODE RÉEL : seulement avec --reel ET le fichier de feu vert (config.FICHIER_FEU_VERT) contenant exactement config.PHRASE_FEU_VERT.

À chaque passage, pour chaque paire :
  1. un ordre d'achat posé au passage précédent est vérifié : servi → position ouverte (revente prévue 2 h après la bougie d'achat) ;
     non servi → annulé (en réel, la partie servie d'un ordre partiellement exécuté devient la position) ;
  2. une position arrivée à échéance est revendue au marché ;
  3. sans position ni ordre : nouvel achat limité 6 % sous la plus haute clôture de la dernière heure, sauf week-end, écart > 0,5 %, arrêt ou budget épuisé.
Usage : python3 -m live.revolutx_auto.bot [--reel] [--une-fois]   (depuis le dossier trading/)
"""
from __future__ import annotations

import argparse
import json
import math
import time
from datetime import datetime, timezone

from . import config as C
from .client import ClientRevolutX, ErreurAPI, charger_cles

BOUGIE_MS = 15 * 60_000


def maintenant_ms() -> int:
    return int(time.time() * 1000)


def arrondi_bas(x: float, pas: float) -> float:
    return math.floor(x / pas + 1e-9) * pas


def limite_achat(bougies: list[dict]) -> float:
    """bougies terminées, de la plus ancienne à la plus récente."""
    return arrondi_bas(max(float(b["close"]) for b in bougies[-C.FENETRE:]) * (1 - C.BAISSE), C.PAS_PRIX)


def etat_initial() -> dict:
    return {"paires": {p: {"budget": C.BUDGET_PAR_PAIRE_EUR, "ordre": None, "position": None} for p in C.PAIRES},
            "erreurs": 0, "arret": None, "trades": 0}


class Pilote:
    def __init__(self, client: ClientRevolutX, reel: bool = False, etat: dict | None = None, journal=None, horloge=maintenant_ms):
        self.client, self.reel, self.horloge = client, reel, horloge
        self.etat = etat or etat_initial()
        self.journal = journal if journal is not None else []

    # ---------- utilitaires ----------
    def note(self, paire: str, action: str, **d) -> None:
        self.journal.append({"heure": datetime.fromtimestamp(self.horloge() / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M"),
                             "mode": "REEL" if self.reel else "PROPOSITION", "paire": paire, "action": action, **d})

    def engage_total(self) -> float:
        tot = 0.0
        for s in self.etat["paires"].values():
            if s["ordre"]:
                tot += s["ordre"]["quantite"] * s["ordre"]["prix"]
            if s["position"]:
                tot += s["position"]["quantite"] * s["position"]["prix"]
        return tot

    def capital(self) -> float:
        return sum(s["budget"] for s in self.etat["paires"].values())

    def arreter(self, raison: str) -> None:
        if not self.etat["arret"]:
            self.etat["arret"] = raison
            self.note("-", "ARRET", raison=raison)

    # ---------- un passage ----------
    def passage(self) -> None:
        t = self.horloge()
        fin = t - t % BOUGIE_MS                                 # début de la bougie en cours = fin des bougies terminées
        if self.capital() < (1 - C.PERTE_MAX) * C.PLAFOND_TOTAL_EUR:
            self.arreter(f"perte supérieure à {C.PERTE_MAX:.0%}")
        for paire in C.PAIRES:
            try:
                bg = [b for b in self.client.bougies(paire, fin - 12 * BOUGIE_MS, fin) if int(b["start"]) + BOUGIE_MS <= fin]
                bg.sort(key=lambda b: int(b["start"]))
                self.traiter(paire, bg, fin)
                self.etat["erreurs"] = 0
            except ErreurAPI as e:
                self.etat["erreurs"] += 1
                self.note(paire, "ERREUR", detail=str(e)[:200])
                if self.etat["erreurs"] >= C.ERREURS_MAX:
                    self.arreter(f"{C.ERREURS_MAX} erreurs d'API consécutives")
        if self.capital() < (1 - C.PERTE_MAX) * C.PLAFOND_TOTAL_EUR:
            self.arreter(f"perte supérieure à {C.PERTE_MAX:.0%}")

    def traiter(self, paire: str, bg: list[dict], fin: int) -> None:
        s = self.etat["paires"][paire]
        derniere = bg[-1] if bg else None
        # 1. ordre d'achat du passage précédent
        if s["ordre"]:
            o = s["ordre"]
            if self.reel:
                try:
                    d = self.client.ordre(o["id"])
                except ErreurAPI as e:
                    self.arreter(f"ordre {o['id']} non reconnu par Revolut X ({paire}) : {str(e)[:80]}")
                    raise
                statut = d.get("status") or d.get("state")
                servi = float(d.get("filled_quantity") or 0)
                prix = float(d.get("average_fill_price") or o["prix"])
                if statut == "rejected":
                    self.arreter(f"ordre refusé par Revolut X ({paire})")
                elif statut not in ("filled", "cancelled", "canceled"):
                    self.client.annuler(o["id"])
            else:
                b = next((x for x in bg if int(x["start"]) == o["bougie"]), None)
                if b is None:
                    raise ErreurAPI(f"bougie {o['bougie']} absente")
                servi = o["quantite"] if float(b["low"]) < o["prix"] * (1 - C.PENETRATION_PROPOSITION) else 0.0
                prix = min(o["prix"], float(b["open"]))
            s["ordre"] = None
            if servi > 0:
                s["position"] = {"quantite": servi, "prix": prix, "vente": o["bougie"] + C.DUREE_BOUGIES * BOUGIE_MS}
                self.note(paire, "ACHAT SERVI", quantite=servi, prix=prix)
            else:
                self.note(paire, "ACHAT NON SERVI (annulé)", prix=o["prix"])
        # 2. revente à échéance
        p = s["position"]
        if p and fin >= p["vente"]:
            q = f"{arrondi_bas(p['quantite'], C.PAS_QUANTITE):.8f}"
            if self.reel:
                d = self.client.ordre_vente_marche(paire, q)
                prix = float(self.client.ordre(d["venue_order_id"]).get("average_fill_price") or 0) or float(derniere["close"])
                frais = 0.0009                                       # suivi prudent du capital (frais de vente au marché)
            else:
                prix, frais = float(derniere["close"]), 0.0009 + 0.0003   # clôture de la dernière bougie ≈ ouverture de la suivante
            gain = p["quantite"] * (prix * (1 - frais) - p["prix"])
            s["budget"] = min(C.BUDGET_PAR_PAIRE_EUR, s["budget"] + gain)   # les gains ne sont pas réinvestis au-delà de 250 €
            s["position"] = None
            self.etat["trades"] += 1
            self.note(paire, "VENTE", quantite=p["quantite"], prix=prix, gain_eur=round(gain, 2))
        # 3. nouvel ordre d'achat
        if s["position"] or s["ordre"] or self.etat["arret"] or len(bg) < C.FENETRE:
            return
        if C.PAS_DE_WEEKEND and datetime.fromtimestamp(fin / 1000, timezone.utc).weekday() >= 5:
            return
        c = self.client.carnet(paire)
        a, b = float(c["asks"][0]["price"]), float(c["bids"][0]["price"])
        if (a - b) / ((a + b) / 2) > C.ECART_MAX:
            self.note(paire, "PAS D'ACHAT : écart trop large", ecart=round((a - b) / ((a + b) / 2), 5))
            return
        prix = limite_achat(bg)
        montant = min(s["budget"], C.BUDGET_PAR_PAIRE_EUR, C.PLAFOND_TOTAL_EUR - self.engage_total())
        quantite = arrondi_bas(montant / prix, C.PAS_QUANTITE)
        if montant < 10 or quantite * prix > C.BUDGET_PAR_PAIRE_EUR + 1e-6 or self.engage_total() + quantite * prix > C.PLAFOND_TOTAL_EUR + 1e-6:
            return
        oid = None
        if self.reel:
            oid = self.client.ordre_limite_achat(paire, f"{quantite:.8f}", f"{prix:.2f}")["venue_order_id"]
        s["ordre"] = {"id": oid, "prix": prix, "quantite": quantite, "bougie": fin}
        # pas de note à chaque passage : l'ordre est replacé toutes les 15 min (96 fois par jour)


def envoi_reel_autorise() -> bool:
    return C.FICHIER_FEU_VERT.exists() and C.FICHIER_FEU_VERT.read_text().strip() == C.PHRASE_FEU_VERT


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reel", action="store_true")
    ap.add_argument("--une-fois", action="store_true")
    a = ap.parse_args()
    if a.reel and not envoi_reel_autorise():
        raise SystemExit(f"Envoi réel refusé : le fichier {C.FICHIER_FEU_VERT} doit contenir exactement : {C.PHRASE_FEU_VERT}")
    C.DOSSIER.mkdir(parents=True, exist_ok=True)
    client = ClientRevolutX(*charger_cles(C.FICHIER_CLE_API, C.FICHIER_CLE_PRIVEE)) if a.reel else ClientRevolutX()
    etat = json.loads(C.FICHIER_ETAT.read_text()) if C.FICHIER_ETAT.exists() else None
    while True:
        t = maintenant_ms()
        attente = BOUGIE_MS - t % BOUGIE_MS + 20_000           # 20 s après la clôture, le temps que Revolut X publie la bougie
        if not a.une_fois:
            time.sleep(attente / 1000)
        pilote = Pilote(client, reel=a.reel, etat=etat)
        if C.FICHIER_ARRET.exists():
            pilote.arreter("fichier ARRET présent")
        pilote.passage()
        etat = pilote.etat
        C.FICHIER_ETAT.write_text(json.dumps(etat, indent=1))
        if pilote.journal:
            neuf = not C.FICHIER_JOURNAL.exists()
            with C.FICHIER_JOURNAL.open("a") as f:
                if neuf:
                    f.write("heure;mode;paire;action;details\n")
                for l in pilote.journal:
                    det = {k: v for k, v in l.items() if k not in ("heure", "mode", "paire", "action")}
                    f.write(f"{l['heure']};{l['mode']};{l['paire']};{l['action']};{json.dumps(det, ensure_ascii=False)}\n")
        if etat["arret"]:
            C.FICHIER_ARRET.write_text(etat["arret"] + "\n")
        if a.une_fois:
            break


if __name__ == "__main__":
    main()
