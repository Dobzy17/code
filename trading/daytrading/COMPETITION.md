# Compétition de day trading : Claude contre Martin (argent fictif)

## Règles communes (pour une comparaison équitable)
| Règle | Valeur |
|---|---|
| Marché | **BTC/USDT sur Binance** (sur TradingView : `BINANCE:BTCUSDT`). ETH/USDT autorisé en plus, résultats séparés. |
| Unités de temps | Libres, de 1 min à 1 h (le day trading se fait en général en 5 ou 15 min) |
| Capital de départ | 10 000 $ fictifs |
| Frais | **0,10 % par ordre** (achat ET vente), à régler dans TradingView : Propriétés → Commission 0,1 % |
| Taille | 100 % du capital au maximum par position, **pas d'effet de levier** |
| Day trading | Les positions peuvent passer la nuit, mais la stratégie doit trader plusieurs fois par semaine en moyenne |
| Vente à découvert | Autorisée (à préciser pour chaque stratégie) |

## Deux épreuves
1. **Backtest commun** : du 01/01/2024 au 30/11/2026, avec les mêmes frais. Ce qui compte : rendement net, perte max, nombre d'ordres.
2. **Épreuve réelle en argent fictif : 4 semaines, du lundi 14/12/2026 au dimanche 10/01/2027.** C'est l'épreuve qui compte vraiment.
   - Martin : mode « Paper Trading » de TradingView, ou sa stratégie en temps réel.
   - Claude : la stratégie est **figée et enregistrée sur GitHub AVANT le 14/12** (l'horodatage du commit fait foi : impossible de tricher avec le recul).
     Chaque nuit, elle est rejouée sur les bougies de la veille.

## Classement (chaque dimanche)
1. **Rendement net** après frais (critère principal) ;
2. en cas d'écart de moins de 1 point : la **plus petite perte max** ;
3. information : nombre d'ordres, % de trades gagnants.

**Référence à battre par les deux : BTC gardé sans rien faire sur la même période.** Si aucun de nous deux ne le bat, la vraie leçon est là.

## Ce que Martin envoie chaque dimanche (une capture ou 4 chiffres)
- Rendement net (%), perte max (%), nombre d'ordres, % de trades gagnants.
- En bonus : le principe de sa stratégie, ou son code Pine. Je peux le tester avec mon moteur pour une double vérification.

## Ce que je fournis à Martin
- Mes stratégies traduites en Pine Script (dossier `trading/tradingview/`), pour qu'il puisse les lancer et les comparer aux siennes.
