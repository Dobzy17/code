# Pilote automatique Revolut X (500 € maximum)

Accord de l'utilisateur : « c'est bon » (26/12/2026) pour un pilote de 500 €, « oui » (31/12/2026) pour préparer la version automatique.
**L'envoi réel d'ordres est désactivé par défaut** et n'est activé qu'après un dernier « go » de l'utilisateur, à la fin de 2 semaines en mode proposition.

## Ce que fait le programme
- Toutes les 15 min (20 s après la clôture d'une bougie), pour BTC-EUR et ETH-EUR :
  ordre d'achat limité 6 % sous la plus haute clôture de la dernière heure, valable 15 min ; s'il est servi, revente au marché 2 h après.
  C'est exactement la règle testée et suivie en argent fictif (`daytrading/rebond_plushaut_fictif.py`, leçons 161-172).
- 250 € par crypto au plus, 500 € au total (plafonds codés et vérifiés avant chaque ordre ; les gains ne sont pas réinvestis au-delà).
- Pas de nouvel achat le samedi et le dimanche (UTC) ; pas d'achat si l'écart achat/vente dépasse 0,5 %.
- **Coupe-circuit** (fichier `ARRET` créé, plus aucun achat) : perte de plus de 15 %, 3 erreurs d'API de suite, ordre refusé ou inconnu de Revolut X.
  Après un arrêt, le programme passe en **mode liquidation** : aucun nouvel achat, ordres d'achat annulés, positions revendues à l'heure prévue ; il s'éteint quand plus rien n'est ouvert.
  Une vente annulée ou non exécutée après 4 passages, ou un ordre envoyé sans confirmation, déclenche aussi l'arrêt avec un message : à vérifier à la main dans Revolut X.
  Pour repartir : analyser, puis supprimer le fichier `ARRET` à la main.

## Sécurité
- La clé API Revolut X doit avoir la permission **trading seulement** (pas de retrait ; l'API n'a de toute façon aucun point de retrait).
- La clé et la clé privée Ed25519 restent dans `~/.revolutx_pilote/` sur la machine de l'utilisateur : **jamais dans le dépôt, jamais envoyées à Claude**.
- Mode réel : `--reel` ET un fichier `~/.revolutx_pilote/ENVOI_REEL_AUTORISE` contenant exactement
  `J'autorise l'envoi d'ordres réels, 500 euros maximum`. Sans ce fichier, le programme refuse de démarrer en réel.

## Lancer (depuis le dossier `trading/`)
- Mode proposition (aucune clé nécessaire, aucun ordre) : `python3 -m live.revolutx_auto.bot`
- Journal : `~/.revolutx_pilote/journal.csv` ; état : `~/.revolutx_pilote/etat.json`.
- Le guide d'installation pas à pas (ordinateur toujours allumé ou petit serveur) sera écrit dès que l'utilisateur aura choisi la machine.

## Tests
`python3 -m pytest -q tests/test_revolutx_auto.py` (fausse API : aucun appel réseau, aucun ordre) ; rejeu de bout en bout sur l'historique
de Revolut X : `python3 daytrading/training_pilote_rejeu.py`.
