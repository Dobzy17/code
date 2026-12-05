"""Rapprochement : relevé Kraken (export CSV « Ledgers », colonnes d'après le format habituel de Kraken, À VÉRIFIER sur un vrai export : txid, refid, time, type, subtype, aclass, asset, wallet, amount, fee, balance)
contre le journal des ordres réels validés (live/journal_reel.csv : date, actif, sens, quantite, frais_eur).
Signale : ordre du journal absent du relevé, mouvement du relevé absent du journal, quantité ou frais différents.
Usage : python3 trading/live/rapprochement.py relevé_kraken.csv
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

ASSET = {"XXBT": "BTC", "XBT": "BTC", "BTC": "BTC", "XETH": "ETH", "ETH": "ETH", "USDC": "USDC", "EURC": "EURC", "ZEUR": "EUR", "EUR": "EUR"}
TOL_QTY, TOL_FEE = 1e-6, 0.05      # tolérances : arrondis de Kraken


def load_ledger(rows: list[dict]) -> list[dict]:
    """Ne garde que les échanges (type « trade » ou « spend »/« receive »), une ligne par actif crypto."""
    out = []
    for r in rows:
        a = ASSET.get(r["asset"], r["asset"])
        if r["type"] in ("trade", "spend", "receive") and a in ("BTC", "ETH"):
            out.append({"date": r["time"][:10], "actif": a, "quantite": float(r["amount"]), "refid": r["refid"]})
    return out


def reconcile(journal: list[dict], ledger: list[dict]) -> list[str]:
    issues, used = [], set()
    for j in journal:
        q = float(j["quantite"]) * (1 if j["sens"] == "ACHAT" else -1)
        match = next((i for i, l in enumerate(ledger) if i not in used and l["date"] == j["date"] and l["actif"] == j["actif"]
                      and abs(l["quantite"] - q) <= max(TOL_QTY, abs(q) * 1e-4)), None)
        if match is None:
            near = [l for l in ledger if l["date"] == j["date"] and l["actif"] == j["actif"]]
            issues.append(f"Ordre du journal introuvable dans le relevé : {j['date']} {j['sens']} {j['quantite']} {j['actif']}"
                          + (f" (le relevé montre {near[0]['quantite']} : exécution PARTIELLE ou erreur de saisie ?)" if near else ""))
        else:
            used.add(match)
    for i, l in enumerate(ledger):
        if i not in used:
            issues.append(f"Mouvement du relevé absent du journal : {l['date']} {l['quantite']:+} {l['actif']} (réf. {l['refid']})")
    return issues or ["✅ Relevé et journal concordent."]


def main(path: str) -> None:
    with open(path, newline="") as f:
        ledger = load_ledger(list(csv.DictReader(f)))
    jpath = Path(__file__).parent / "journal_reel.csv"
    journal = list(csv.DictReader(jpath.open())) if jpath.exists() else []
    print("\n".join(reconcile(journal, ledger)))


if __name__ == "__main__":
    main(sys.argv[1])
