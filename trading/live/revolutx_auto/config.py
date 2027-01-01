"""Réglages FIXES du pilote automatique (accord de l'utilisateur du 31/12/2026). Ne pas augmenter le risque.
Règle identique à daytrading/rebond_plushaut_fictif.py (figée le 28/12/2026) : achat limité 6 % sous la plus haute clôture des 4 dernières bougies
de 15 min, revente au marché 2 h après l'achat."""
from __future__ import annotations

from pathlib import Path

PAIRES = ("BTC-EUR", "ETH-EUR")             # liste blanche : aucune autre paire ne peut être tradée
BUDGET_PAR_PAIRE_EUR = 250.0                # jamais plus par ordre
PLAFOND_TOTAL_EUR = 500.0                   # jamais plus engagé au total (codé en dur, vérifié avant chaque ordre)
BAISSE = 0.06                               # limite = plus haute clôture des FENETRE dernières bougies × (1 − BAISSE)
FENETRE = 4                                 # 4 bougies de 15 min = 1 h
DUREE_BOUGIES = 8                           # revente 2 h après la bougie d'achat
PENETRATION_PROPOSITION = 0.002             # en mode proposition, achat compté seulement si le plus bas passe 0,2 % sous la limite
PAS_DE_WEEKEND = True                       # aucun NOUVEL achat le samedi et le dimanche (UTC), leçon 171
PERTE_MAX = 0.15                            # coupe-circuit : arrêt si le capital du pilote baisse de plus de 15 %
ECART_MAX = 0.005                           # pas de nouvel achat tant que l'écart achat/vente dépasse 0,5 %
ERREURS_MAX = 3                             # arrêt après 3 erreurs d'API consécutives
PAS_PRIX, PAS_QUANTITE = 0.01, 1e-8         # pas de cotation BTC/EUR et ETH/EUR (configuration publique Revolut X, 01/01/2027)

DOSSIER = Path.home() / ".revolutx_pilote"  # sur la machine de l'utilisateur, HORS du dépôt : état, journal, clé
FICHIER_CLE_API = DOSSIER / "cle_api.txt"           # la clé API (texte), jamais dans le dépôt
FICHIER_CLE_PRIVEE = DOSSIER / "cle_privee.pem"     # clé privée Ed25519 (PEM), jamais dans le dépôt
FICHIER_ETAT = DOSSIER / "etat.json"
FICHIER_JOURNAL = DOSSIER / "journal.csv"
FICHIER_ARRET = DOSSIER / "ARRET"                   # présent = coupe-circuit déclenché (à supprimer à la main après analyse)
FICHIER_FEU_VERT = DOSSIER / "ENVOI_REEL_AUTORISE"  # l'envoi réel exige ce fichier contenant exactement PHRASE_FEU_VERT
PHRASE_FEU_VERT = "J'autorise l'envoi d'ordres réels, 500 euros maximum"
