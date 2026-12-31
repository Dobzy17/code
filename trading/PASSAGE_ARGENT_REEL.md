# Passer à l'argent réel : les conditions

> **Règle absolue (18/11/2026) : AUCUN argent réel tant que l'utilisateur n'a pas dit explicitement « c'est bon ».**
> Même si toutes les conditions ci-dessous sont remplies. D'ici là : entraînement uniquement. Le dépôt ne contient
> aucun code capable d'envoyer un ordre.
>
> **26/12/2026 : l'utilisateur a dit « c'est bon »**, en réponse à : « commencer en argent réel avec 500 €, toi passant les ordres que je te propose ».
> Périmètre accordé : pilote de **500 €**, ordres passés **à la main par l'utilisateur**, sur proposition du robot. Aucun accès au compte avec droit de retrait,
> aucun code qui envoie d'ordre. Plateforme visée : Revolut X. Tout élargissement (montant, automatisation) demande un nouvel accord explicite.
>
> **31/12/2026 : l'utilisateur a dit « oui » pour PRÉPARER la version automatique** (programme qui passe lui-même les ordres sur Revolut X avec une clé
> qui autorise le trading mais PAS les retraits). Conditions fixées : plafond 500 €, BTC/ETH seulement, d'abord 2 semaines en mode proposition (aucun ordre envoyé),
> la clé reste sur la machine de l'utilisateur (jamais dans le dépôt ni dans une session), coupe-circuit. **L'envoi réel d'ordres ne sera activé qu'après un dernier
> « go » explicite de l'utilisateur à la fin du mode proposition.**

## Feu vert seulement si TOUT est vrai

| # | Condition | État au 14/12/2026 |
|---|---|---|
| 1 | Au moins 3 mois de simulation sans bug ni jour manqué non expliqué | ⏳ jour 33/90 |
| 2 | Les ordres simulés correspondent à ce que le backtest aurait fait les mêmes jours | 🟢 semaines 1 à 4 conformes (écart 0,00 %) ; à revérifier chaque dimanche |
| 3 | Les deux leçons « à tester ensuite » qui concernent le risque sont faites (univers sans biais, test glissant) | ✅ univers sans biais (14/11) + test glissant (15/11) |
| 4 | L'utilisateur a choisi un montant qu'il accepte de voir baisser de 50 % sans paniquer | 🟢 par défaut : pilote de 500 € (18/11), modifiable |
| 5 | Le coupe-circuit et les plafonds sont codés dans le module réel, et testés | 🟢 codés et testés en mode proposition ; revue de sécurité faite le 01/12 (3 défauts corrigés, 9 tests d'incident) |
| 7 | Les deux comptes séparés (PEA / Kraken) sont simulés et le rééquilibrage par versements est testé | 🟡 simulé le 25/11 (leçon 50) : plus de gain, mais la part crypto dérive jusqu'à 86 % ; plafond de 50 % proposé (leçon 53, 26/11) |
| 6 | Source de cours fiable à l'heure d'exécution (bougie terminée) | 🟡 Yahoo fiable sur la valeur, pas sur l'heure ; ✅ crypto : clôtures Kraken terminées (18/11) ; 🟡 ETF : secours `yahoo_last_close` prêt et vérifié en réel (clôture ACWI du 01/12 retrouvée le 02/12), à brancher avec accord |

Date la plus proche réaliste : **mi-février 2027**.

## Le montage concret (France)

**Cœur (70 %) : ETF monde dans un PEA**
- Le PEA est l'enveloppe fiscale la plus avantageuse : après 5 ans, plus d'impôt sur le revenu,
  seulement les prélèvements sociaux.
- ETF MSCI World ou ACWI éligibles PEA (versions « swap » d'Amundi, iShares, BNP…), achetés une fois par mois.
- **Aucun robot nécessaire** : un virement et un ordre mensuels, ou un plan d'investissement programmé.
  Les tests montrent qu'aucune règle active ne fait mieux sur les actions.
- Courtiers : il en existe des dizaines (Boursorama, Fortuneo, Bourse Direct, Trade Republic, Saxo, XTB…).
  Choisir sur les frais et sur le fait d'**ouvrir un PEA en France** (certains n'en proposent pas).

**Satellite (30 % maximum) : BTC + ETH avec la règle de tendance, sur Kraken**
- Kraken est **agréé MiCA** (Central Bank of Ireland, passeport européen) et figure sur la liste blanche de l'AMF.
  Son API est gratuite, et la bibliothèque open source `ccxt` la gère déjà.
- Frais (grille officielle Kraken Pro depuis juillet 2026) : palier 1 0,40 % maker / 0,80 % taker ; palier 2 (≥ 2 500 $ sur 30 j) 0,30 % / 0,60 %.
  Passer par Kraken Pro ou l'API, jamais par l'achat simple. Pour le robot de long terme (quelques ordres par an), c'est acceptable.
- **Day trading (rebond à −4 %) : Kraken est TROP CHER** (leçons 137, 141, 142) : sur 2018-2023, même BTC perd −48 % avec ces frais.
- **Binance est FERMÉ aux résidents français depuis le 1er juillet 2026** (pas d'agrément MiCA, radié par l'AMF le 2 juillet 2026) : exclu.
- **Plateforme candidate pour le rebond : Revolut X** (agréée MiCA ; frais officiels 0 % maker / 0,09 % taker, page « crypto exchange fees » de Revolut) :
  BTC +53 % (2018-2023) / +35 % (2024-2026), ETH +188 % / +32 % (leçon 144). Repli : Bitvavo (0,15/0,25, à vérifier). Écart du carnet mesuré le 23/12 : 0,05-0,06 % (✅). Liste blanche de l'AMF : ✅ Revolut Digital Assets Europe Ltd, agrément MiCA (CySEC, Chypre, 21/10/2025) avec passeport en France.
  Clés API : ✅ option « lecture seule » ; la documentation de l'API ne prévoit que les données du compte et les ordres, pas de retrait (les retraits se font dans l'application).
  Prix pendant les chutes : ✅ décembre 2026, creux de Revolut X corrélés à 0,95-0,97 avec Binance, et 6 achats de rebond sur 6 identiques (leçons 167-168).
  Reste à vérifier : écart achat/vente pendant une chute (mesure nocturne en cours ; 0,04 % en semaine, 0,19-0,23 % les nuits de week-end et de fête).
- **Astuce fiscale légale :** en France, un échange de crypto contre une autre crypto (y compris un stablecoin)
  n'est **pas imposable** : seule la conversion en euros l'est. Quand la tendance se retourne, le robot
  vend donc en **USDC ou EURC** (stablecoins conformes MiCA), pas en euros. L'impôt est reporté jusqu'au retrait.
  Il reste un risque, faible mais réel, que le stablecoin perde sa parité.
- Sécurité : clé API **sans droit de retrait** et limitée à l'adresse IP du serveur. L'argent ne peut alors
  que s'échanger, jamais sortir du compte.

## Fiscalité à prévoir (à vérifier sur impots.gouv.fr)
- Plus-values crypto converties en euros : flat tax de **30 % ou 31,4 %** selon les sources pour 2026
  (hausse de la CSG votée dans la LFSS 2026 ; les sources se contredisent). Exonération si le total des cessions
  de l'année est inférieur à 305 €.
- Déclarer chaque année : formulaire **2086** (plus-values), **2042-C**, **3916-bis** (compte crypto à l'étranger,
  amende si oubli). Depuis 2026, les plateformes transmettent aussi les données au fisc (DAC8).

## Garde-fous du module réel (à coder avant le premier euro)
1. Montant maximal par ordre et par jour, codé en dur.
2. Coupe-circuit : −35 % depuis le plus haut → arrêt total ; seul un humain peut relancer.
3. Le robot refuse d'agir si les données ont plus de 48 h ou si un cours bouge de plus de 40 % en un jour
   (donnée probablement erronée).
4. Mode « proposition » le premier mois : le robot prépare les ordres, l'utilisateur valide d'un clic.
5. Journal de chaque ordre réel, rapproché chaque semaine du relevé Kraken.

## Montant : pilote par défaut (18/11/2026, l'utilisateur a dit « fais au mieux »)

Claude ne connaît pas la situation financière de l'utilisateur : ce montant est un **défaut prudent**, pas un conseil personnalisé.

**Avant le premier euro, trois conditions de bon sens :**
1. Une épargne de précaution de 3 à 6 mois de dépenses existe déjà, sur un livret, et on n'y touche pas.
2. Pas de dette à taux élevé en cours (crédit à la consommation, découvert) : la rembourser rapporte plus, et c'est sans risque.
3. Jamais d'argent emprunté, ni d'argent prévu pour le loyer, les factures ou un projet proche.

**Phase pilote, 3 mois après le feu vert :**
- **500 € au total**, répartis comme le robot : 350 € en ETF monde dans un PEA, 150 € en BTC/ETH sur Kraken avec la règle de tendance.
  Une baisse de 50 % coûterait 250 €. L'objectif n'est pas de gagner, mais de vérifier que tout fonctionne avec de l'argent réel
  (ordres, frais, déclarations).
- Plafonds du module réel : 250 € par ordre, 500 € par jour.
- Mode proposition : le robot propose, l'utilisateur valide chaque ordre à la main.

**Ensuite, seulement si le pilote est conforme au modèle :**
- Ajouter une somme mensuelle fixe que l'utilisateur ne regrettera pas (par exemple 50 à 100 €/mois).
  Investir régulièrement réduit le risque de tout investir au plus haut.
- Garder la crypto à 30 % au maximum de l'ensemble, et rééquilibrer une fois par an.
- Relever les plafonds en proportion, jamais pour « rattraper » une perte.
