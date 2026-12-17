# Ordres limités simulés honnêtement (exécution seulement si le prix passe SOUS la limite)

## BTC

| Stratégie | Frais maker | Trades 2018-2023 | Total 2018-2023 | Trades 2024-2026 | Total 2024-2026 | Gain moyen / trade |
|---|---|---|---|---|---|---|
| Rebond (limite −3 %, 2 h) | 0.1 % | 273 | +23.1% | 30 | +37.1% | +0.23% |
| Rebond (limite −3 %, 2 h) | 0.075 % | 273 | +31.8% | 30 | +38.1% | +0.25% |
| Rebond (limite −3 %, 2 h) | 0.02 % | 273 | +53.2% | 30 | +40.4% | +0.31% |
| Retour au VWAP (limite au seuil −2σ) | 0.1 % | 379 | -72.6% | 146 | -19.8% | -0.24% |
| Retour au VWAP (limite au seuil −2σ) | 0.075 % | 379 | -69.9% | 146 | -16.8% | -0.22% |
| Retour au VWAP (limite au seuil −2σ) | 0.02 % | 379 | -63.0% | 146 | -9.8% | -0.16% |

## ETH

| Stratégie | Frais maker | Trades 2018-2023 | Total 2018-2023 | Trades 2024-2026 | Total 2024-2026 | Gain moyen / trade |
|---|---|---|---|---|---|---|
| Rebond (limite −3 %, 2 h) | 0.1 % | 454 | +116.6% | 90 | +21.5% | +0.24% |
| Rebond (limite −3 %, 2 h) | 0.075 % | 454 | +142.7% | 90 | +24.3% | +0.27% |
| Rebond (limite −3 %, 2 h) | 0.02 % | 454 | +211.6% | 90 | +30.6% | +0.32% |
| Retour au VWAP (limite au seuil −2σ) | 0.1 % | 397 | -73.1% | 187 | -41.1% | -0.24% |
| Retour au VWAP (limite au seuil −2σ) | 0.075 % | 397 | -70.3% | 187 | -38.2% | -0.22% |
| Retour au VWAP (limite au seuil −2σ) | 0.02 % | 397 | -63.1% | 187 | -31.5% | -0.16% |


## Robustesse du rebond en ordre limité (frais maker 0,10 %)

| Actif | Chute | Durée | Exigence d'exécution | Trades 18-23 | Total 18-23 | Trades 24-26 | Total 24-26 | Gain moyen |
|---|---|---|---|---|---|---|---|---|
| BTC | −2.5% | 1 h | 0.0% sous la limite | 492 | -64% | 53 | +16% | -0.12% |
| BTC | −2.5% | 2 h | 0.0% sous la limite | 444 | -38% | 52 | +36% | +0.01% |
| BTC | −2.5% | 4 h | 0.0% sous la limite | 401 | +94% | 48 | +2% | +0.21% |
| BTC | −3.0% | 1 h | 0.0% sous la limite | 294 | -25% | 30 | +25% | +0.03% |
| BTC | −3.0% | 2 h | 0.0% sous la limite | 273 | +23% | 30 | +37% | +0.23% |
| BTC | −3.0% | 2 h | 0.2% sous la limite | 230 | +24% | 29 | +36% | +0.26% |
| BTC | −3.0% | 2 h | 0.5% sous la limite | 171 | -40% | 21 | +21% | -0.10% |
| BTC | −3.0% | 4 h | 0.0% sous la limite | 242 | +68% | 28 | +17% | +0.32% |
| BTC | −4.0% | 1 h | 0.0% sous la limite | 122 | +49% | 13 | +19% | +0.51% |
| BTC | −4.0% | 2 h | 0.0% sous la limite | 116 | +51% | 13 | +30% | +0.62% |
| BTC | −4.0% | 4 h | 0.0% sous la limite | 108 | +66% | 13 | +21% | +0.67% |
| ETH | −2.5% | 1 h | 0.0% sous la limite | 834 | -24% | 155 | +18% | +0.03% |
| ETH | −2.5% | 2 h | 0.0% sous la limite | 751 | +36% | 141 | -1% | +0.09% |
| ETH | −2.5% | 4 h | 0.0% sous la limite | 647 | +64% | 135 | +4% | +0.15% |
| ETH | −3.0% | 1 h | 0.0% sous la limite | 502 | +28% | 98 | +49% | +0.16% |
| ETH | −3.0% | 2 h | 0.0% sous la limite | 454 | +117% | 90 | +21% | +0.24% |
| ETH | −3.0% | 2 h | 0.2% sous la limite | 385 | -24% | 82 | +28% | +0.07% |
| ETH | −3.0% | 2 h | 0.5% sous la limite | 311 | -47% | 65 | +2% | -0.08% |
| ETH | −3.0% | 4 h | 0.0% sous la limite | 407 | +376% | 84 | -3% | +0.40% |
| ETH | −4.0% | 1 h | 0.0% sous la limite | 213 | +132% | 36 | +34% | +0.54% |
| ETH | −4.0% | 2 h | 0.0% sous la limite | 196 | +286% | 34 | +30% | +0.81% |
| ETH | −4.0% | 4 h | 0.0% sous la limite | 177 | +343% | 33 | +14% | +0.88% |
| BTC | −4,0 % | 2 h | 0.2% sous la limite | 100 | +36% | 12 | +33% | +0.64% |
| BTC | −4,0 % | 2 h | 0.5% sous la limite | 79 | -3% | 11 | +22% | +0.32% |
| BTC | −4,0 % | 2 h | 1.0% sous la limite | 57 | -9% | 10 | +26% | +0.34% |
| ETH | −4,0 % | 2 h | 0.2% sous la limite | 172 | +134% | 29 | +27% | +0.66% |
| ETH | −4,0 % | 2 h | 0.5% sous la limite | 147 | +78% | 25 | +16% | +0.54% |
| ETH | −4,0 % | 2 h | 1.0% sous la limite | 110 | +5% | 20 | +21% | +0.31% |
