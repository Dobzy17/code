# Carte des idées : ce qui rapporte, ce qui ne rapporte pas (8 décembre 2026, 91 leçons)

Critère unique : **plus d'argent qu'un ETF monde gardé sans rien faire, après frais et impôts, sans risque caché.**
Numéros = leçons de `LECONS.md`.

## ✅ Ce qui a passé tous les tests (et ce qui est dans le robot)

| Idée | Pourquoi ça marche | Preuve |
|---|---|---|
| **ETF monde dans un PEA, gardé en permanence** | Croissance mondiale, frais minimes, impôt réduit après 5 ans | 36, 59, 73 ; aucune règle active ne l'a battu (23, 29, 33, 37, 47, 55, 83) |
| **Crypto (BTC+ETH) avec la règle de tendance 150 j ±3 %** | Évite les grandes baisses (−77 % → −4 % en 2018 ; −35 % en décembre 2026) | 1-2, 9, 14, 22 ; en vrai depuis le 12/11 : robot −2,7 % contre −33 % sans la règle |
| **Sortie de la crypto vers un stablecoin (USDC), pas vers l'euro** | L'impôt est reporté au retrait final : environ +25 % de capital | 35, 71, 75 |
| **Part crypto d'environ 30 %, plafonnée à 50 % (à décider)** | Meilleur rendement pour le risque, sans tout miser sur une plateforme | 53, 69 |
| **Placer d'un coup plutôt qu'étaler** | Gagne environ 7 fois sur 10 | 56 |
| **Garder le dollar (ETF non couvert) pour un investisseur en euros** | Le dollar amortit les krachs (−46 % au lieu de −56 %) | 73 |

## 🟡 Utile comme assurance, pas comme source de profit

| Idée | Ce que ça fait | Leçons |
|---|---|---|
| 10 % d'or | Réduit toujours la pire baisse ; le rendement dépend de la période | 34, 60, 76 |
| Règle de Sahm, tendance si inflation forte | Protège sur 70 ans de S&P 500, mais a COÛTÉ 3 à 8 points par an sur l'ETF réel du PEA depuis 2018 | 51, 64, 81, 83 |
| Obligations en euros | Moins de grosses baisses, environ −1 point par an par tranche de 10 % | 24, 57 |

## ❌ Ce qui fait perdre de l'argent (malgré la réputation)

| Famille | Exemples testés | Leçons |
|---|---|---|
| Courir après ce qui monte | Radar de 45 marchés, rotation sectorielle, thèmes « à la mode » (uranium −94 %, solaire −95 %), momentum sur actions | 29, 37, 44, 65, 72 |
| Acheter ce qui baisse | Marchés les plus faibles, « acheter la chute » en crypto, replis dans la tendance, peur extrême | 30, 43, 80, 88 |
| Produits « à revenu » | ETF à options (QYLD −9,9 points par an), ETF dividendes | 40, 55 |
| Signaux macro ou alternatifs qui ne passent pas hors échantillon | Courbe des taux, stress du crédit, positions COT, activité blockchain, hash ribbons, saisonnalité | 39, 45, 47, 54, 61, 89-91 |
| Paris à levier inaccessibles proprement | Carry trade sur devises | 48 |
| Choisir parmi les cryptos | Altcoins choisis à l'époque, BTC ou ETH selon la force relative | 8, 63, 85 |
| Raffiner la règle crypto | Plusieurs durées, cassures Donchian, achat progressif, décision hebdomadaire | 52, 66, 79 |

## Les 5 pièges qui ont produit de FAUX bons résultats pendant l'entraînement
1. **Le biais du survivant** : tester des actifs choisis parce qu'ils ont réussi (14 cryptos actuelles, 90 géants actuels, Nvidia). (10, 38, 72)
2. **Le réglage chanceux** : un résultat qui ne tient que pour UN paramètre (top 5 sur 3 ans : ×8,7, puis ×3 à ×5 dès qu'on change le paramètre). (44)
3. **Les données fausses** : bonds de +3 000 % chez Yahoo (×12 sur un backtest). (12)
4. **Les bugs de simulation** : quantité résiduelle après une vente, comptage faux, mauvaise période. (46, 8)
5. **Tester sur le mauvais actif** : ce qui marche sur 70 ans de S&P 500 en dollars peut échouer sur l'ETF du PEA en euros. (83)

## Conclusion pratique
Le profit vient d'**un montage simple bien tenu** (PEA monde + crypto avec règle de tendance + stablecoin + discipline),
pas d'un signal magique. Le travail utile restant, c'est la fiabilité (données, garde-fous, procédure), et c'est là que portent les derniers exercices.
