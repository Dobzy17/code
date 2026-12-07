# Quand la règle reviendrait-elle à l'achat ? (simulation de scénarios, pas une prévision)

| Actif | Prix actuel | Seuil d'achat aujourd'hui | Scénario | Seuil dans 30 j | 60 j | 90 j | Premier jour d'achat dans le scénario |
|---|---|---|---|---|---|---|---|
| BTC-USD | 46,386 $ | 74,563 $ | prix plat | 70,874 $ | 65,347 $ | 58,048 $ | pas avant 120 jours |
| BTC-USD | 46,386 $ | 74,563 $ | remontée de 2 %/semaine | 71,305 $ | 67,094 $ | 62,074 $ | 2027-03-13 |
| BTC-USD | 46,386 $ | 74,563 $ | baisse de 1 %/semaine | 70,665 $ | 64,533 $ | 56,254 $ | pas avant 120 jours |
| ETH-USD | 1,431 $ | 2,243 $ | prix plat | 2,151 $ | 1,979 $ | 1,736 $ | pas avant 120 jours |
| ETH-USD | 1,431 $ | 2,243 $ | remontée de 2 %/semaine | 2,164 $ | 2,033 $ | 1,860 $ | 2027-03-08 |
| ETH-USD | 1,431 $ | 2,243 $ | baisse de 1 %/semaine | 2,144 $ | 1,954 $ | 1,681 $ | pas avant 120 jours |

_Le seuil baisse avec le temps (les prix élevés de l'été sortent de la moyenne), mais un prix PLAT ne suffit jamais : la moyenne finit par rejoindre le prix, qui ne la dépasse donc jamais de 3 %. Il faut une vraie remontée pour que le robot rachète (environ 3 mois à +2 %/semaine)._
