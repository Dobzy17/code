# Carte des idées — DAY TRADING (17/12/2026, leçons 101 à 120)

Terrain : BTC et ETH sur Binance, bougies de 1 min à 1 h, 2018-2026. Réglage sur 2018-2023, jugement sur 2024-2026.
Frais 0,10 % par ordre, plus le glissement **mesuré** (amplitude de la 1re minute).

## La règle d'or découverte : en intraday, ce sont les COÛTS qui décident
- 0,11 % par ordre × 5 ordres par jour = **200 % du capital par an**. Toute stratégie fréquente meurt (leçons 101 et 107).
- Acheter « au marché » pendant une chute coûte **0,45 à 1 % de glissement caché** dans la première minute (leçons 113 et 116).
  Un backtest qui l'oublie ment complètement.
- Un fort taux de trades gagnants ne veut RIEN dire : 84-86 % de gagnants et −41 %/an (leçons 115 et 117).

## ✅ La seule piste solide à ce jour
| Idée | Résultat | Réserves |
|---|---|---|
| **Rebond en ordre LIMITÉ : ordre d'achat 4 % sous la dernière clôture de 15 min, revente 2 h après l'exécution** (leçon 120) | Gain moyen par trade +0,3 à +0,6 % après frais, même si on exige que le prix passe 1 % SOUS la limite ; positif sur BTC et ETH, sur les 2 périodes et pour 1, 2 ou 4 h | Peu de trades (BTC environ 4 à 15 par an, ETH 10 à 30) ; 2019 perdante ; le prix ne reste que 2 min en médiane sous la limite et les meilleurs trades sont les mèches d'une minute (leçon 122) ; tous les seuils de −3,5 à −6 % positifs, sortie fixe à 2 h la meilleure (leçon 123) ; en argent fictif depuis le 18/12 |
| **Même règle sur un panier SOL, BNB, XRP, DOGE, ADA + filtre « pas d'achat après −35 % en 7 jours »** (leçons 125-126) | 4 actifs sur 5 positifs en 2024-2026 sans réglage (XRP +109 %, ADA +50 %, SOL +35 %, BNB +9 %, DOGE −12 %) | Risque d'effondrement (LUNA, FTT −87 %) : filtre utile mais pas contre une fraude ; capital réparti sur 5 ; en argent fictif depuis le 19/12. ⚠️ Sur les grosses cryptos de 2022 (liste fixée d'avance), seulement 7 sur 14 positives en 2024-2026 (leçon 138) : biais du survivant probable |

## 🟡 Positif, mais fragile
| Idée | Pourquoi fragile |
|---|---|
| Retour au VWAP au marché (stratégie de compétition) | Avec le coût réel, environ +0,04 % par trade : du bruit (leçon 116) |

## ❌ Testé et écarté
| Idée | Résultat 2024-2026 après frais | Leçon |
|---|---|---|
| Heures « favorables » | −98 % | 102 |
| Cassure d'ouverture (Wall Street) | −15 à −26 %/an | 103, 107 |
| Momentum intraday (dernière demi-heure) | −45 %/an | 106 |
| Cassure de volatilité (Larry Williams) | −6 à −28 %/an (sauf ETH x=0,7) | 112 |
| Rebond au marché après chute | ≈ 0 par trade avec le glissement réel | 113 |
| Strategy001 / UniversalMACD (freqtrade) | −41 % / −0,4 à −5 %/an | 115, 117 |
| Supertrend 1 h | −16 à −29 %/an | 118 |
| Retour au VWAP en ordre limité | −10 à −41 % | 119 |
| Acheter les actions US qui ouvrent en forte hausse (même sur cassure de la 1re heure) | −0,2 à −1,7 % par trade ; le seul positif vient d'un trade à +484 % | 132, 133 |
| Rebond en ordre limité hors crypto (21 marchés) | 19 sur 21 négatifs | 129 |
| Acheter la nuit / la journée (ETF) | frais > gain | 134 |
| Rebond « au calme » au marché (1re bougie verte) | BTC +12 %, ETH −1 % ; mais −33 / −44 % sur 2018-2023 | 114, 124 |

## Ce qui reste ouvert
- **Plateforme réelle en France** : Binance fermé aux Français depuis juillet 2026 ; candidate Revolut X (0 % / 0,09 %, leçon 144).
- **Frais de la plateforme réelle** : le rebond ne tient qu'avec ~0,10 % de frais (Binance, Bitpanda) ; avec Kraken Pro (0,40 % / 0,80 %), même BTC perd sur 2018-2023 (leçons 141-142). Sortir en ordre limité ne sauve pas la stratégie.
- Vérifier en ARGENT FICTIF, en temps réel, si les ordres limités à −4 % sont vraiment exécutés comme le backtest le suppose (c'est la vraie inconnue).
- Les frais « maker » réels selon la plateforme (Binance 0,10 % en palier de base ; Kraken Pro à vérifier) : ils changent tout.

## 28/12/2026 — nouvelle stratégie en argent fictif
- **Rebond sous le plus haut de la dernière heure** (BTC/ETH, −6 %, 2 h, coûts Revolut X) : 2024-2026 BTC +34 %, ETH +51 % ; plus robuste que la règle figée sans les meilleurs trades.
  Figée le 28/12, suivie chaque nuit (`rebond_plushaut_fictif.py`). Ne marche pas sur les cryptos effondrées : BTC/ETH seulement.
- Version manuelle (1-2 passages par jour) : rejetée (leçons 158-159). Momentum intraday des ETF US : rejeté (leçon 163).
