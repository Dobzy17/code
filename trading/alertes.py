"""Résumé d'alertes à mettre EN TÊTE du rapport de nuit (exercice opérationnel du 04/12/2026).
Alertes : coupe-circuit actif ; désaccord robot fictif / proposition Kraken ; retard de données ≥ 3 nuits de suite ;
mouvement crypto de plus de 8 % en un jour (information) ; nuit manquée.
Usage : python3 trading/alertes.py  (à lancer après paper.py, propose.py et compare.py)
"""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
MEM = ROOT / "state" / "alertes_memoire.json"


def decisions_paper(text: str) -> dict[str, bool]:
    """{'BTC': True si investi, ...} depuis le journal du robot fictif."""
    out = {}
    for sym in ("BTC", "ETH"):
        m = re.search(rf"\*\*{sym}-USD\*\* cible (\d+)%", text)
        if m:
            out[sym] = int(m.group(1)) > 0
    return out


def decisions_kraken(text: str) -> dict[str, bool]:
    out = {}
    for sym in ("BTC", "ETH"):
        m = re.search(rf"\*\*{sym}-EUR\*\*.*?cible (\d+)%", text)
        if m:
            out[sym] = int(m.group(1)) > 0
    return out


def build(paper_log: str, kraken_text: str, halted: bool, data_status: str, delay_streak: int,
          moves: dict[str, float], missed: int) -> list[str]:
    alerts = []
    if halted:
        alerts.append("🔴 COUPE-CIRCUIT ACTIF : le robot ne passe plus d'ordre. À faire : relire LECONS.md et décider (la relance est humaine).")
    p, k = decisions_paper(paper_log), decisions_kraken(kraken_text)
    if not p or not k:
        alerts.append("🔴 Impossible de lire une des deux décisions (robot fictif ou Kraken) : vérifier les journaux de la nuit.")
    else:
        for sym in p:
            if sym in k and p[sym] != k[sym]:
                alerts.append(f"🟠 DÉSACCORD sur {sym} : robot fictif {'investi' if p[sym] else 'cash'}, Kraken {'investi' if k[sym] else 'cash'}. "
                              "Cause probable : cours proche d'un seuil, source différente. Ne rien faire en réel avant d'avoir compris.")
    if delay_streak >= 3:
        alerts.append(f"🟠 Données de l'ETF en retard {delay_streak} nuits de suite ({data_status}) : brancher la clôture de secours ou changer de source.")
    if missed:
        alerts.append(f"🟠 {missed} nuit(s) manquée(s) : vérifier que la tâche planifiée tourne.")
    for sym, mv in moves.items():
        if abs(mv) >= 0.08:
            alerts.append(f"ℹ️ {sym} a bougé de {mv:+.0%} en un jour (information ; la règle décide seule, rien à faire).")
    return alerts or ["🟢 Aucune alerte."]


def main():
    today = date.today().isoformat()
    log = (ROOT / "logs" / f"{today}.md")
    paper_log = log.read_text() if log.exists() else ""
    prop = ROOT / "live" / "derniere_proposition.md"
    kraken = prop.read_text() if prop.exists() else ""
    state = json.loads((ROOT / "state" / "portfolio.json").read_text())
    mem = json.loads(MEM.read_text()) if MEM.exists() else {"delay_streak": 0, "last": None}
    from calendrier import data_status
    from data import load_prices, patch_last_close
    from live.kraken_data import daily_closes
    from paper import missed_nights
    acwi = load_prices(["ACWI"], start="2026-10-01", max_age_hours=2)["ACWI"].dropna()
    acwi, _ = patch_last_close(acwi, "ACWI")   # même clôture de secours que le robot et la comparaison (18/12/2026)
    status = data_status(acwi.index[-1].date(), date.today(), "ACWI")
    if mem.get("last") != today:
        mem["delay_streak"] = mem.get("delay_streak", 0) + 1 if status.startswith("RETARD") else 0
    moves = {}
    for sym, t in (("BTC", "BTC-USD"), ("ETH", "ETH-USD")):
        s = daily_closes(t)
        moves[sym] = s.iloc[-1] / s.iloc[-2] - 1
    missed = missed_nights(mem.get("last"), today) if mem.get("last") else 0
    alerts = build(paper_log, kraken, state.get("halted", False), status, mem["delay_streak"], moves, missed)
    mem["last"] = today
    MEM.write_text(json.dumps(mem))
    text = f"# Alertes — {today}\n\n" + "\n".join(f"- {a}" for a in alerts) + "\n"
    (ROOT / "logs" / f"alertes-{today}.md").write_text(text)
    print(text)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(ROOT))
    main()
