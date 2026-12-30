"""Une seule commande pour toute la routine de nuit, dans le bon ordre, avec un compte rendu clair des échecs.
Une étape en échec n'empêche pas les suivantes (sauf si elle est marquée « bloquante »), et rien n'est caché.
Usage : python3 trading/nuit.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
STEPS = [  # (nom lisible, script, bloquante ?)
    ("Robot fictif", "paper.py", True),
    ("Proposition réelle (Kraken, mode proposition)", "live/propose.py", False),
    ("Comparaison aux références", "compare.py", False),
    ("Veille hors marché", "veille.py", False),
    ("Alertes", "alertes.py", False),
    ("Day trading : compétition (stratégie figée)", "daytrading/strategie_competition.py", False),
    ("Day trading : rebond en ordre limité (argent fictif)", "daytrading/rebond_fictif.py", False),
    ("Day trading : rebond en ordre limité, panier de 5 cryptos (argent fictif)", "daytrading/rebond_panier_fictif.py", False),
    ("Day trading : rebond sous le plus haut de la dernière heure (argent fictif)", "daytrading/rebond_plushaut_fictif.py", False),
    ("Revolut X : écart achat/vente du carnet (lecture seule)", "daytrading/revolutx_carnet.py", False),
    ("Revolut X : bougies publiques ajoutées à l'historique (lecture seule)", "daytrading/revolutx_bougies.py", False),
]


def run_steps(steps, runner) -> list[tuple[str, bool, str]]:
    """runner(script) -> (ok, sortie). Renvoie (nom, ok, extrait de sortie) pour chaque étape lancée."""
    report = []
    for name, script, blocking in steps:
        ok, out = runner(script)
        report.append((name, ok, out.strip().splitlines()[-1] if out.strip() else ""))
        if not ok and blocking:
            report.append(("(arrêt)", False, f"étape bloquante « {name} » en échec : les étapes suivantes ne sont pas lancées"))
            break
    return report


def subprocess_runner(script: str) -> tuple[bool, str]:
    p = subprocess.run([sys.executable, str(ROOT / script)], capture_output=True, text=True, timeout=900)
    return p.returncode == 0, p.stdout + p.stderr


def main() -> int:
    report = run_steps(STEPS, subprocess_runner)
    print("# Routine de nuit\n")
    for name, ok, last in report:
        print(f"- {'✅' if ok else '❌'} {name}" + ("" if ok else f" — {last}"))
    return 0 if all(ok for _, ok, _ in report) else 1


if __name__ == "__main__":
    raise SystemExit(main())
