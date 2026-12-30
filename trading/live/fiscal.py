"""Préparation de la déclaration fiscale crypto (France, particulier, art. 150 VH bis du CGI — formulaire 2086).

Règle française : seules les cessions contre des EUROS (ou un bien/service) sont imposables ; les échanges
crypto ↔ crypto, y compris vers un stablecoin, ne le sont pas. Pour chaque cession :
    plus-value = prix de cession − prix total d'acquisition × (prix de cession / valeur globale du portefeuille)
puis le prix total d'acquisition est réduit de la fraction utilisée. Total annuel net imposable au prélèvement forfaitaire
(30 % ou 31,4 % selon les sources pour 2026), sauf si le total des cessions de l'année est ≤ 305 €.
À vérifier chaque année sur impots.gouv.fr (notice du 2086). Ce module ne remplace pas un conseil fiscal.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Op:
    date: str
    kind: str                 # "achat_eur" | "vente_eur" | "echange" (crypto ↔ crypto/stablecoin : non imposable)
    eur: float                # montant en euros (prix payé ou prix de cession, frais déduits)
    portfolio_value: float = 0.0   # valeur globale de TOUT le portefeuille crypto juste avant la cession (vente_eur)


def form_2086(ops: list[Op], year: int, tax_rate: float = 0.30) -> dict:
    acq = 0.0
    lines, total_sales = [], 0.0
    for o in sorted(ops, key=lambda x: x.date):
        if o.kind == "achat_eur":
            acq += o.eur
        elif o.kind == "vente_eur":
            if o.portfolio_value <= 0:
                raise ValueError(f"valeur globale du portefeuille manquante pour la cession du {o.date}")
            used = acq * o.eur / o.portfolio_value
            pv = o.eur - used
            acq -= used
            if o.date.startswith(str(year)):
                lines.append({"date": o.date, "prix_cession": round(o.eur, 2), "valeur_portefeuille": round(o.portfolio_value, 2),
                              "fraction_acquisition": round(used, 2), "plus_value": round(pv, 2)})
                total_sales += o.eur
    net = sum(x["plus_value"] for x in lines)
    exempt = total_sales <= 305
    return {"annee": year, "cessions": lines, "total_cessions": round(total_sales, 2), "plus_value_nette": round(net, 2),
            "exonere_seuil_305": exempt, "impot_estime": 0.0 if exempt or net <= 0 else round(net * tax_rate, 2),
            "prix_acquisition_restant": round(acq, 2),
            "rappel": "Formulaire 3916-bis : déclarer chaque compte d'actifs numériques ouvert à l'étranger (ex. Kraken), même sans cession."}
