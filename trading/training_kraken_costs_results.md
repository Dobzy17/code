# Coûts réels Kraken (données publiques du 2026-12-02 02:14 UTC)

| Paire | Écart achat/vente | Glissement 75 € | 250 € | 500 € | Coût d'un aller simple à 250 € si frais 0,25 % | si frais 0,40 % |
|---|---|---|---|---|---|---|
| BTC/EUR | 0.001% | 0.000% | 0.000% | 0.000% | **0.25%** | **0.40%** |
| ETH/EUR | 0.004% | 0.000% | 0.001% | 0.001% | **0.25%** | **0.40%** |
| BTC/USDC | 0.009% | 0.000% | 0.000% | 0.000% | **0.25%** | **0.40%** |
| ETH/USDC | 0.016% | 0.005% | 0.006% | 0.006% | **0.26%** | **0.41%** |
| BTC/EURC | 0.162% | 0.000% | -0.000% | -0.000% | **0.33%** | **0.48%** |
| USDC/EUR | 0.011% | 0.000% | 0.000% | 0.000% | **0.26%** | **0.41%** |
| EURC/EUR | 0.010% | 0.000% | 0.000% | 0.000% | **0.26%** | **0.41%** |

Backtests : 0,20 % par aller simple. Un ordre à cours limité (« maker ») paie les frais maker et évite l'écart achat/vente, mais il peut ne pas être exécuté tout de suite.
_L'API publique ne publie pas les frais (champ vide) : 0,25 % et 0,40 % sont des hypothèses encadrant les chiffres des sources tierces (0,16 % à 0,40 % sur Kraken Pro) ; la grille officielle sur kraken.com fait foi. L'achat « simple » de l'application coûte nettement plus (environ 1 % + écart)._
