# Fiche jour J — à garder sous la main (1 page)

> Rien de tout ceci avant ton « c'est bon » explicite. Détails : `PROCEDURE_JOUR_J.md` et `PROCEDURE_INCIDENTS.md`.

## Le montage
- **PEA** : ETF Monde éligible PEA, non couvert en euros (choix final selon les frais officiels, leçon 68). Versement mensuel. On n'y touche pas.
- **Kraken Pro** : BTC + ETH avec la règle de tendance, refuge en **USDC** (stablecoin), une partie en **EURC** possible pour répartir le risque d'émetteur (leçon 127). Clé API **lecture seule**. Jamais de droit de retrait.
- Part crypto visée : 30 % ; plafond 50 % vérifié chaque janvier (si accord, leçon 53).

## Chaque nuit (automatique, rien à faire)
Le robot écrit sa proposition dans `live/derniere_proposition.md` et les alertes en tête du rapport.

## Quand une proposition contient un ordre (quelques fois par an)
1. Lire la proposition : actif, sens, montant (≤ 250 € par ordre, ≤ 500 € par jour).
2. Sur **Kraken Pro** (pas l'achat « simple ») : ordre **limité**, au prix du marché ou très proche.
3. Après exécution : me donner la quantité réellement obtenue → je mets `holdings.json` à jour.
4. Si « POSSIBLE DOUBLON » s'affiche : ne rien valider avant la mise à jour de `holdings.json`.

## Chaque dimanche (10 minutes)
- Exporter le relevé Kraken (CSV « Ledgers ») → `python3 trading/live/rapprochement.py relevé.csv` → doit afficher ✅.
- Lire le bilan de la semaine.

## En cas d'alerte
| Alerte | Que faire |
|---|---|
| 🔴 Coupe-circuit | Ne rien faire dans l'urgence. Relire les leçons, en parler, décider à froid. |
| 🟠 Désaccord robot / Kraken | Ne rien passer en réel avant d'avoir compris. |
| 🟠 Données en retard | Rien ; le robot réessaie. Au bout de 3 nuits, on change de source. |
| ℹ️ Gros mouvement | Rien : la règle décide seule. Surtout ne pas « acheter la chute » (leçon 80). |

## Une fois par an
- Formulaire **3916-bis** (compte Kraken), même sans vente. Formulaire **2086** seulement si des cryptos ont été vendues contre des euros
  (`live/fiscal.py` prépare les chiffres).
- Vérifier les jours fériés de l'année dans `calendrier.py`.

## Les 3 règles d'or
1. Ne jamais augmenter le risque pour « se refaire ».
2. Ne jamais abandonner la règle de tendance après une série de petites pertes : tout le profit vient de quelques grandes tendances (leçon 19).
3. Ne jamais donner à personne (ni à Claude) un accès qui permette de RETIRER l'argent.
