# S'entraîner sur TradingView (gratuit)

Deux scripts Pine Script reproduisent la règle crypto du robot (moyenne 150 jours, zone de ±3 %).

## 1. Vérifier mes chiffres avec la plateforme (5 minutes)
1. Ouvrir TradingView, graphique **BTCUSD** (ou ETHUSD) en **unité de temps 1 jour**.
2. En bas : **Éditeur Pine** → coller le contenu de `robot_tendance_crypto.pine` → **Ajouter au graphique**.
3. Onglet **Testeur de stratégie** : comparer avec `reference.md` (mêmes réglages : 10 000 $, 100 % investi, frais 0,25 %, depuis le 01/07/2018).

| Actif | Mon calcul : rendement total | Perte max | Allers-retours |
|---|---|---|---|
| BTC | +1 488 % | −46 % | 15 |
| ETH | +1 539 % | −67 % | 14 |

Des écarts de quelques pour cent sont normaux (source de prix différente, heure de clôture des bougies, frais). Un écart **énorme** = un bug chez moi
ou chez TradingView : me le dire, c'est exactement le genre de vérification qui rend le robot plus fiable.

## 2. Suivre le robot en direct
`robot_tendance_indicateur.pine` colore le graphique (vert = investi, rouge = cash), affiche l'écart à la moyenne et propose deux **alertes**
(« Signal d'achat », « Signal de vente ») qu'on peut recevoir sur son téléphone.

## 3. Le mode « Paper Trading » de TradingView
TradingView propose un compte d'argent fictif. Tu peux y reproduire à la main les ordres que propose le robot chaque nuit : c'est un bon
entraînement à l'exécution réelle (ordres limités, quantités, frais) avant le jour J. Je n'y ai pas accès : c'est ton compte.
