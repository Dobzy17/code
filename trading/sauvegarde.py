"""Sauvegarde de l'état du robot (positions, journal, historique, comparaisons, alertes, mémoire du module réel).
Crée trading/sauvegardes/etat-AAAA-MM-JJ.tar.gz + son empreinte SHA-256, et sait VÉRIFIER/RESTAURER une archive.
But : pouvoir tout reconstruire si le dépôt GitHub devenait inaccessible. L'utilisateur télécharge l'archive une fois par mois.
`live/holdings.json` (positions réelles, données personnelles) est inclus seulement s'il existe ; l'archive ne doit pas être partagée.
Usage : python3 trading/sauvegarde.py            → crée l'archive
        python3 trading/sauvegarde.py --verifier F → contrôle l'empreinte et le contenu
"""
from __future__ import annotations

import hashlib
import sys
import tarfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
CONTENT = ["state", "logs", "live/holdings.json", "live/memoire.json", "LECONS.md", "PASSAGE_ARGENT_REEL.md"]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def create(dest_dir: Path, root: Path = ROOT, day: str | None = None) -> Path:
    dest_dir.mkdir(parents=True, exist_ok=True)
    out = dest_dir / f"etat-{day or date.today().isoformat()}.tar.gz"
    with tarfile.open(out, "w:gz") as tar:
        for item in CONTENT:
            p = root / item
            if p.exists():
                tar.add(p, arcname=item)
    (out.with_name(out.name + ".sha256")).write_text(f"{sha256(out)}  {out.name}\n")
    return out


def verify(archive: Path) -> list[str]:
    """Liste de problèmes (vide = archive intacte et contenant l'essentiel)."""
    issues = []
    sig = archive.with_name(archive.name + ".sha256")
    if not sig.exists():
        issues.append("empreinte .sha256 absente")
    elif sig.read_text().split()[0] != sha256(archive):
        issues.append("EMPREINTE DIFFÉRENTE : archive modifiée ou corrompue")
    try:
        with tarfile.open(archive) as tar:
            names = tar.getnames()
        for must in ("state/portfolio.json", "state/journal.csv", "state/equity.csv"):
            if must not in names:
                issues.append(f"fichier essentiel absent : {must}")
    except tarfile.TarError as e:
        issues.append(f"archive illisible : {e}")
    return issues


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--verifier":
        problems = verify(Path(sys.argv[2]))
        print("✅ Archive intacte." if not problems else "❌ " + " ; ".join(problems))
        return
    out = create(ROOT / "sauvegardes")
    print(f"Sauvegarde créée : {out} ({out.stat().st_size / 1024:.0f} Ko) — vérification : {verify(out) or 'OK'}")


if __name__ == "__main__":
    main()
