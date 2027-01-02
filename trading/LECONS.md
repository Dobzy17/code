# Ce que l'entraînement m'a appris

**Objectif : le PROFIT.** Chaque test est jugé sur une question : combien d'argent en plus, après frais et impôts,
par rapport à l'ETF monde seul, et avec quel risque de grosse perte ? Une idée qui ne rapporte pas plus est écartée,
même si elle est séduisante.

Mémoire écrite du robot : chaque leçon vient d'un test reproductible (`research.py`, `training.py`).
On ajoute une ligne à chaque nouveau test, on n'efface jamais une leçon qui dérange.

## 13 novembre 2026 — tests de résistance (`training_results.md`)

1. **Le suivi de tendance crypto est réel, mais moins spectaculaire que le backtest le laisse croire.**
   SMA150 : +62 %/an avant 2021, puis seulement +31 %/an après. Il faut s'attendre à ce que l'avenir soit encore
   moins bon que 2021+. Les études récentes observent aussi cette usure (Quantpedia).
2. **Son vrai atout, c'est d'éviter les catastrophes, pas de gagner plus.**
   En 2018 : −4 % au lieu de −77 %. En 2022 : −16 % au lieu de −65 %. En 2026 : −5 % au lieu de −28 %.
   Dans les années de forte hausse, il gagne MOINS que l'achat-conservation (2020 : +187 % contre +395 %).
3. **Plusieurs signaux combinés (Donchian) divisent les pertes, sans améliorer le rendement ajusté du risque.**
   Perte max 2021+ : −34 % au lieu de −50 %, mais Sharpe 0,79 contre 0,83. Pas de raison de changer le robot pour ça.
4. **Ajuster la taille à la volatilité, c'est un réglage de risque, pas une source de profit.**
   Pertes max ÷ 3, rendement ÷ 3. C'est utile pour l'argent réel : on choisit la perte qu'on peut supporter.
5. **Diversifier sur 14 cryptos** donne le meilleur Sharpe (1,14 après 2021), mais ces 14 cryptos sont celles qui ont
   survécu jusqu'à aujourd'hui (biais du survivant). Je ne m'y fie pas tant que je n'ai pas testé un univers sans ce biais.
6. **Les frais comptent peu à ce rythme** (SMA150 : +40,5 % → +37,4 % avec des frais de 0,5 %),
   **et un retard de 2 jours aussi.** La stratégie est donc exécutable par un robot qui tourne une fois par nuit.
7. **Même la meilleure version perd de l'argent environ 1 année sur 5** (simulation de 2 000 années possibles).
   Une année négative ne prouvera pas que la stratégie est cassée.

## 14 novembre 2026 — sans biais du survivant (`training_survivor_results.md`)

Paniers = les ~20 premières cryptos AU DÉBUT de la période (début 2018 : 15 sur 19 sont en perte
aujourd'hui ; début 2021 : 12 sur 20), y compris celles qui ont disparu.

8. **Le suivi de tendance NE protège PAS un panier d'altcoins avec une simple moyenne mobile.**
   Panier 2018 + SMA150 : +3,8 %/an, perte max −81 %. C'est pire que de garder BTC seul (+19,9 %/an).
   Les altcoins meurent lentement et la moyenne mobile se fait piéger à chaque faux rebond.
9. **Le meilleur résultat, c'est BTC seul avec la tendance, et c'est stable sur les deux départs :**
   +33,2 %/an (perte max −57 %) depuis 2018, et +25,1 %/an (perte max −45 %) depuis 2021.
10. **La leçon 5 était bien gonflée par le biais du survivant.** « Donchian + volatilité cible, 14 cryptos » :
    Sharpe 1,14 avec les survivants, contre 0,83 (2018) et 0,92 (2021) avec les vrais paniers.
    Ça reste correct (pertes max d'environ −13 %), mais ce n'est pas meilleur que BTC seul.
11. **Les cassures combinées (Donchian) résistent bien mieux que la moyenne mobile sur les altcoins**
    (panier 2018 : +16,7 %/an contre +3,8 %/an). Si un jour on trade des altcoins, ce sera avec cette méthode, jamais avec la SMA.
12. **Les données gratuites de Yahoo contiennent de fausses valeurs** (BTG, ICX : bonds de +300 à +3 000 % en un jour
    qui retombent le lendemain). Ces erreurs avaient multiplié par 12 un backtest. Elles sont maintenant neutralisées
    (`clean_spikes`, test unitaire ajouté). Ce nettoyage prudent efface aussi quelques vrais bonds (DOGE en janvier 2021) :
    les paniers 2021 sont donc légèrement sous-estimés.

**Proposition du 14/11 (retirée le 15/11, voir leçon 13) :** passer le satellite à BTC seul.

## 15 novembre 2026 — BTC seul ou BTC+ETH, et test glissant (`training_sleeve_results.md`)

Portefeuille complet testé (70 % ACWI + 30 % crypto avec tendance), frais 0,20 %.

13. **Retirer ETH ne change presque rien : je retire ma proposition d'hier.**
    Depuis 2021 : Sharpe 0,99 avec BTC seul, contre 1,04 avec BTC+ETH ; même perte max (≈ −28 %).
    BTC seul ne gagne que 5 années sur 9. La leçon 9 opposait BTC à un panier de 20 altcoins ; ETH, lui,
    n'en est pas un, et il apporte un peu de diversification. **Le robot reste tel quel.**
13 bis. Le test fait sur un satellite seul (leçon 9) ne se transpose pas au portefeuille complet : dans le
    portefeuille, l'ETF monde (70 %) écrase les écarts. Il faut toujours tester le portefeuille qu'on détient réellement.
14. **Ré-optimiser le réglage chaque année n'aide pas, et c'est même parfois pire.** Test glissant 2021+ :
    BTC seul passe d'un Sharpe de 0,99 (fixe SMA150) à 0,85 (réglage ré-choisi chaque année), avec une perte max de −39 % au lieu de −29 % ;
    pour BTC+ETH, c'est identique (1,05 contre 1,04). Le « meilleur réglage du passé » change presque chaque année
    (SMA50, 150 ou 200). **Règle retenue : on garde SMA150 fixe, on ne ré-optimise jamais sur les résultats récents.**
15. **La première semaine réelle correspond exactement au calcul.** −0,73 % = baisse d'ACWI (−0,84 % × 70 %)
    + frais d'achat (0,14 %). Le robot fait ce que le modèle dit.

## 16 novembre 2026 — fiabilité des données (`training_datacheck_results.md`)

16. **Sur BTC et ETH, les cours Yahoo sont fiables.** Comparés à Kraken sur 719 jours : écart médian de 0,02 %,
    écart max de 0,5 %, aucun jour au-delà de 1 %, et **0 décision différente** du robot sur 570 jours.
    Contre Binance (en USDT) : 1 seule décision différente sur 849 jours. Les erreurs de la leçon 12 touchent
    les petites cryptos, pas BTC ni ETH.
17. **Le vrai problème, c'est l'heure, pas la qualité.** À 3h13, Yahoo n'a pas encore la clôture de la veille,
    mais donne déjà le cours du jour en cours (vieux de 2 h). Le robot décide donc sur un cours
    intrajournalier, alors que le backtest décide sur des clôtures. Avec l'écart actuel (BTC 11 % sous sa moyenne),
    ça ne change rien. Mais un jour où le cours est tout près de la moyenne, la décision pourrait différer du backtest.

**ACCEPTÉ le 18/11/2026, en production :** pour la crypto, le robot prend les clôtures
**Kraken** (bougies terminées) au lieu de Yahoo, avec Yahoo en secours. C'est cohérent avec le passage au réel,
puisque Kraken sera la plateforme d'exécution. Les règles de la stratégie ne changent pas, seulement la source des cours.

## 17 novembre 2026 — faux signaux en marché sans tendance (`training_whipsaw_results.md`)

18. **La règle perd sur environ 2 trades sur 3, et c'est normal.** BTC : 10 gagnants sur 33 trades depuis mi-2018.
    ETH : 13 sur 34. Mais un gagnant moyen rapporte +72 % (BTC) ou +110 % (ETH), alors qu'un perdant moyen ne coûte que −5 à −7 %.
19. **Tout le profit vient de quelques grandes tendances.** Les 3 meilleurs trades multiplient le capital
    par 22 (BTC) ou 32 (ETH) ; tous les autres trades ensemble font PERDRE (×0,74 et ×0,64).
    Conséquence pratique : **ne jamais couper la règle après une série de pertes**, sinon on rate le trade
    qui paie tout. C'est la principale cause d'échec des humains avec ce type de stratégie.
20. **Les faux signaux coûtent cher en marché sans tendance.** Trades de moins de 30 jours : 22 pour BTC
    (19 perdants, coût cumulé −55 %) et 21 pour ETH (−59 %). 2025-2026 sont typiques : BTC a fait 10 trades
    en 2025-26, dont 8 faux signaux, pour un résultat de 0 % (2025) puis −15 % (2026).
21. **Yahoo est parfois en retard d'un jour de bourse entier** (clôture ACWI du lundi 16/11 absente le mardi à 3h13,
    même en téléchargement séparé). Ça confirme la condition 6 : il faut une source fiable à l'heure d'exécution.

## 17 novembre 2026 (journée, à la demande) — zone tampon, multi-actifs, module réel

22. **Une zone tampon ne rapporte pas plus, mais elle divise les ordres par deux.** Avec une zone de 0 à 5 %, le Sharpe reste
    entre 1,00 et 1,04 après 2021 (à chaque fois, aucune amélioration de rendement), mais le nombre d'ordres crypto passe de 136
    (sans zone) à 70 (zone de 2 %) puis 48 (zone de 5 %). Avec la zone de 3 %, la perte max passe de −28,0 % à −25,8 %.
    **Zone de 3 % : ACCEPTÉE le 18/11/2026, en production dans paper.py et live/propose.py**. C'est moins d'ordres, donc moins de frais réels, moins de lignes
    à déclarer, et moins de sensibilité à l'heure du cours (le cours n'est à moins de 2 % de sa moyenne
    que 4 à 5 % des jours).
23. **Le suivi de tendance « des fonds pros », version particulier (8 ETF, achat seulement), ne vaut pas le coup.**
    Depuis 2016 : +3 à +4 %/an (Sharpe 0,48 à 0,60), contre +9,4 %/an (Sharpe 0,90) pour un simple 60/40.
    Il protège en crise (2008 : −1 à −7 % au lieu de −17 % ; 2022 : −6 % au lieu de −16 %), mais il rate trop de hausse.
    L'avantage documenté par les études vient des contrats à terme, de la vente à découvert et de plus de 50 marchés,
    ce qu'un particulier ne reproduit pas avec 8 ETF. **Le cœur du robot reste sans règle.**
    Limite du test : le cash est compté à 0 %, alors qu'il rapporte environ 3-4 % depuis 2023. Ça défavorise un peu les versions avec tendance.
24. **En passant : le 60/40 a battu 100 % ACWI en rendement ajusté du risque** (Sharpe 0,90 contre 0,75 depuis 2016 ;
    perte max −21 % contre −34 %). Si tu crains les fortes baisses, une part d'obligations dans le cœur est une option
    simple. C'est une question de goût du risque, à toi de choisir.
25. **Le module argent réel existe, en mode proposition** (`live/propose.py`). Il prend les clôtures Kraken terminées
    (la bougie de la veille est bien là à l'heure du robot, contrairement à Yahoo) et applique 5 garde-fous testés :
    données trop vieilles, mouvement suspect de plus de 40 %, historique trop court, coupe-circuit, plafonds de 500 € par ordre et 1 000 € par jour.
    Il ne contient **aucun code d'envoi d'ordre** : il écrit une proposition à valider à la main.

## 18 novembre 2026 — rendement du cash (`training_cash_results.md`)

26. **Rémunérer le cash améliore un peu les stratégies avec tendance, mais ne change aucune conclusion.**
    Taux des bons du Trésor US à 3 mois : 0,2 % (2008-2015), 0,9 % (2016-2021), 4,0 % (2022+).
    Robot 70/30 : +18,9 % → +19,4 %/an depuis 2021 (+0,5 point). Crypto seule SMA150 : +30,6 % → +32,5 % (+1,9 point).
    8 ETF avec tendance : +3,6 % → +4,4 à +4,5 %, toujours loin du 60/40 (+9,4 %). **La leçon 23 tient.**
27. **En pratique, ce gain ne s'obtient pas gratuitement.** Le refuge prévu pour la crypto, c'est le stablecoin, qui ne rapporte
    rien par défaut. Pour toucher un taux, il faudrait passer en euros (fonds monétaire), et cette vente est imposable (leçon fiscale
    de PASSAGE_ARGENT_REEL.md). De plus, les taux en euros sont différents des taux US utilisés ici. Pour +0,5 point par an, ça ne vaut pas
    de déclencher l'impôt à chaque signal. **On garde le stablecoin.** À revoir seulement si une rémunération sûre
    et conforme MiCA du stablecoin existe (non vérifié).
28. **Le contrôle croisé tourne chaque nuit** : le robot fictif (Yahoo, USD) et la proposition réelle (Kraken, EUR)
    sont d'accord le 17 et le 18/11 (BTC et ETH sous leur moyenne). Tout désaccord sera signalé.

## 19 novembre 2026 — nuit (rotation sectorielle, peur extrême, incidents)

29. **Bourse — choisir les secteurs « qui montent » ne bat pas l'indice.** 9 ETF sectoriels, top 3 par momentum,
    1999-2026, frais 0,20 % : après 2013, entre +11,0 % et +13,6 %/an selon la durée (3 à 12 mois), contre **+14,2 % pour le S&P 500**
    (Sharpe 0,71 à 0,84 contre 0,88). Avant 2013, quelques versions font un peu mieux que l'indice, mais aucune ne bat les
    9 secteurs à poids égaux (+5,6 %/an). Le seul gain stable, c'est une perte max un peu plus faible (−45 % contre −55 %).
    **Pas d'intérêt pour le robot.**
30. **Hors marché — « acheter la peur extrême » est un mythe sur la crypto.** Depuis 2018, 180 jours après une peur extrême (≤ 15/100),
    BTC a fait en médiane **+3 %, contre +13 % pour un jour quelconque**. Sur 16 épisodes terminés, 9 ont fini en baisse
    (2018, 2022 : −40 à −51 %). La stratégie « acheter et garder 180 jours après chaque peur extrême » fait **−5,7 %/an**
    (Sharpe 0,16), contre +41,6 %/an pour la règle de tendance du robot. Combiner les deux dégrade la tendance (Sharpe 1,04 → 0,66).
    Aujourd'hui, l'indice est à 10/100 : c'est une information sur le moral, **pas un signal d'achat**. La peur extrême accompagne
    souvent une tendance baissière qui continue. Curiosité : l'avidité extrême (≥ 80) a été suivie de +26 % à 90 jours (médiane) ;
    c'est la tendance qui parle, pas un signal de vente.
31. **Opérationnel — 6 incidents répétés et testés** (`live/PROCEDURE_INCIDENTS.md`, `tests/test_incidents.py`) :
    Kraken en panne, historique trop court, données trop vieilles, coupe-circuit, ordre exécuté à moitié. Un défaut a été trouvé
    et corrigé : si Kraken ne répondait pas, le module réel **plantait** sans message. Désormais, il écrit « AUCUN ORDRE »
    avec la raison, et il n'utilise volontairement **aucune source de secours** avec de l'argent réel. Un ordre exécuté à moitié est complété
    sans doublon à la proposition suivante.
32. **Veille installée** (`veille.py`, chaque nuit) : courbe des taux, règle de Sahm, conditions financières, prime de risque,
    taux BCE, positions CFTC (or, pétrole, S&P 500, bitcoin), Peur et Avidité, activité de la blockchain Bitcoin.
    Comparaison quotidienne avec les références : `compare.py` → `state/comparaison.csv`.

## 20 novembre 2026 — nuit (facteurs, or, impôts)

33. **Bourse — les « facteurs » en ETF n'ont pas battu le S&P 500.** Depuis le lancement de chaque ETF :
    momentum +0,3 point par an (bruit), qualité −0,3 point, value −1,4 point, faible volatilité −3,0 points, petites capitalisations −3,2 points.
    Aucun ne gagne nettement plus d'une année sur deux. La « faible volatilité » ne réduit même pas la pire baisse
    (−33 % contre −34 %). Leur corrélation avec SPY est de 0,86 à 0,98 : ce sont presque des copies de l'indice, avec des frais en plus.
    **Le cœur reste un ETF monde simple.**
34. **Autres marchés — l'or protège dans les krachs LENTS, pas dans les krachs rapides.** Krachs de plus de 15 % du S&P 500 depuis 2004 :
    2008-09 : or +24 % (S&P −55 %) ; 2018 : +5 % ; 2025 : +2 %. Mais 2020 (Covid) : −4 %, et 2022 : −7 %. Les obligations
    ont fait mieux en 2020 (+6 %) et bien pire en 2022 (−15 %) : aucun refuge ne marche à tous les coups.
    Ajouter de l'or améliore le portefeuille de façon **régulière sur toute la plage** (0 à 30 %) et sur les deux périodes :
    en 2016+, la perte max passe de −34 % (0 % d'or) à −31 % (10 %) puis −28 % (20 %), à rendement presque identique (+14,4 % → +14,3 %).
    **Limite importante :** 2005-2026 a été une période très favorable à l'or (deux grandes hausses). De plus, la corrélation
    or/actions est aujourd'hui élevée (+0,36 contre +0,07 en médiane) : il protège moins en ce moment.
    **Proposition (en attente de ton accord) : 10 % d'or dans le cœur** (60 % ACWI + 10 % or + 30 % crypto). **Attention fiscale :**
    l'or (ETC) n'est PAS éligible au PEA : il irait sur un compte-titres, imposé à 30 %.
35. **Crypto — vendre en stablecoin plutôt qu'en euros vaut environ +25 % de capital final.** Satellite BTC/ETH avec la règle de tendance,
    2018 → 2026, 10 000 au départ, impôt de 30 % : **123 475** net avec la vente en stablecoin (un seul impôt au retrait)
    contre **99 020** avec la vente en euros à chaque signal (impôt chaque année ; −20 %). Avec un taux de 31,4 % : 121 205 contre 96 115.
    Les impôts payés sont presque les mêmes. La différence vient des intérêts composés sur l'impôt reporté.
    **Le choix du stablecoin est confirmé**, sous réserve du risque de perte de parité (prochain test crypto).
36. **PEA contre compte-titres pour le cœur** : avec le même ETF et 10 000 € placés, le PEA laisse +1 483 € de plus après 10 ans
    et +4 686 € après 20 ans (à 8 %/an). **Le cœur actions va dans un PEA, sans hésiter**, à condition d'utiliser un ETF monde éligible.

## 21 novembre 2026 — nuit (radar de tous les marchés, satellite IA, courbe des taux)

37. **Courir après les marchés « qui montent » fait PERDRE de l'argent par rapport à l'ETF monde.** Radar de 45 ETF
    (pays, secteurs, matières premières, obligations, immobilier), top 5 chaque mois par tendance sur 12 mois :
    depuis 2009, ×2,65 contre **×6,30 pour l'ETF monde sans rien faire**. Le résultat est le même avec le top 3 (×3,54), le top 10 (×3,54)
    ou sans règle de sortie (×2,98) : ce n'est pas un problème de réglage. Après impôts, c'est pire : **1 € devient 1,78 € avec
    le radar** (compte-titres, impôt chaque année) **contre 5,39 € avec l'ETF monde dans un PEA**. Les marchés « chauds » (uranium, pétrole,
    Brésil, biotech, argent) se retournent souvent juste après avoir été les plus forts. **Écarté.**
38. **Satellite IA : le résultat sur Nvidia est un mirage du recul.** Depuis 2010, 10 % de Nvidia porte un portefeuille S&P 500
    de +13,5 % à +16,7 %/an, mais c'est parce qu'on SAIT aujourd'hui que Nvidia a gagné. **Le test honnête**, avec les 6 leaders tech
    choisis en mars 2000 (Microsoft, Cisco, Intel, Oracle, IBM, Qualcomm) : 10 % de satellite = +7,9 %/an contre +7,8 % pour le S&P 500
    seul. Le panier entier a fait ×7,6 en 26 ans, avec **−71 %** en chemin, et ce résultat est encore flatté par l'absence de Lucent et Nortel,
    disparus. Pendant 12 ans (2000-2012), le panier a rapporté **0 %**. La règle de tendance n'y change presque rien. **Pas de satellite IA :**
    l'ETF monde contient déjà Nvidia, Microsoft, etc. à leur juste poids, et il remplace automatiquement les perdants.
39. **Hors marché — la courbe des taux inversée annonce bien les récessions, mais elle ne permet PAS d'en profiter.** 7 inversions depuis 1976 :
    le S&P 500 était encore en HAUSSE 12 mois après 5 d'entre elles (+7 % à +31 %). Les krachs arrivent parfois plus de 2 ans après
    (2005 → krach de 2008). Sortir des actions pendant l'inversion, ou 6, 12 ou 18 mois après : **aucune version ne réduit la pire baisse (−55 %)**,
    et la plupart rapportent moins (2000+ : de +6,6 % à +8,4 % contre +8,0 %). La courbe est aujourd'hui à +0,29 : aucun signal,
    et de toute façon **elle ne sera pas utilisée par le robot**.

## 22 novembre 2026 — nuit (options, stablecoin, nuits manquées)

40. **Options : les ETF « à gros revenu » (calls couverts) font perdre de l'argent par rapport à l'indice.** QYLD : +7,3 %/an contre
    +17,2 % pour le Nasdaq 100 depuis 2014 (×2,46 contre ×7,68). XYLD : −5,7 points par an. JEPI : −4,7. JEPQ : −4,5. Leur « rendement de 8 à 12 % »
    sert surtout à rendre au client son propre capital, tout en lui faisant rater la hausse. Ils baissent un peu moins dans
    les krachs (QYLD −25 % contre −35 %), mais en France, leur revenu est imposé à 30 % chaque année et ils sont exclus du PEA. **Écarté.**
41. **Crypto : le risque du stablecoin est réel mais limité, et il se réduit facilement.** Le satellite est en stablecoin
    **47 % du temps** (100 % en ce moment). Perte de parité de 10 %, comme USDC en séance en mars 2023 : −3 % sur le portefeuille total.
    Faillite totale, comme TerraUSD en 2022 : −30 %. **Proposition (en attente de ton accord) :** répartir le refuge à parts égales
    entre deux stablecoins conformes MiCA d'émetteurs différents (**USDC + EURC**), ce qui limite le pire cas à −15 % ;
    plus une alerte si l'un d'eux cote sous 0,98.
42. **Opérationnel : les nuits manquées sont maintenant détectées et écrites dans le journal** (`missed_nights`, testé).
    Il n'y a rien à « rattraper » : le robot compare chaque nuit ses positions aux cibles du jour et rééquilibre en une fois.
    Premier rééquilibrage réel observé le 22/11 : achat de 188 $ d'ETF après sa chute (passé sous 68 %), exactement selon la règle.

## 23 novembre 2026 — nuit (radar inversé, stress du crédit, rééquilibrage)

43. **Acheter les marchés les plus faibles des 3 dernières années ne marche pas sur les ETF.** 16 pays, 5 plus faibles : ×3,70 depuis 2009,
    contre ×6,08 pour l'ETF monde. Sur 45 marchés, c'est pire (×1,97 à ×3,05, perte max jusqu'à −75 %). Le rattrapage documenté par la recherche
    joue sur 3 à 5 ans ou plus, avec des actions individuelles : il ne se capture pas ici.
44. **Le cas le plus instructif depuis le début : un résultat « trop beau » démonté.** Garder les 5 marchés les plus FORTS sur 3 ans
    donnait ×8,70 contre ×6,08 pour l'ETF monde. La vérification montre que c'est un hasard de réglage : avec 2 ans de recul, ×3,3 à ×4,1 ;
    avec 4 ans, ×5,2 à ×5,8 (moins bien que l'ETF monde). Et sans SMH, XLK et QQQ, que j'avais mis dans la liste en SACHANT qu'ils avaient gagné,
    on tombe à **×4,07**. **Écarté.** La règle pour la suite : un résultat qui ne tient que pour un seul réglage est un piège.
45. **Hors marché — le stress du crédit réduit les krachs, mais il coûte la moitié du rendement.** Sortir des actions quand l'écart de
    crédit Baa dépasse sa moyenne (100, 200 ou 300 jours) : la pire baisse passe de −55 % à −20 % / −36 %, mais le rendement tombe
    de +17,1 % à +6,5 / +8,5 %/an (1987-1999) et de +7,8 % à +4,6 / +6,3 % (2000+). On reste en cash près de la moitié du temps. **Écarté :**
    moins de profit. (L'historique haut rendement de FRED ne remonte plus qu'à 2024 : trop court pour conclure.)
46. **Rééquilibrage : la fréquence compte peu pour le gain, beaucoup pour le nombre d'ordres.** Portefeuille du robot depuis 2018 :
    seuil de 2 points (actuel) +21,2 %/an et 267 ordres ; **seuil de 5 points +22,3 %/an et 109 ordres** ; mensuel +21,6 % ; annuel +21,1 % ;
    jamais +21,2 %, mais perte max −41 % au lieu de −34 %. Rééquilibrer sert à contrôler le risque, pas à gagner plus.
    **Proposition (en attente de ton accord) : passer le seuil de 2 à 5 points.** Le rendement est équivalent, mais il y a 60 % d'ordres en moins
    (moins de frais réels et de lignes à déclarer). Un bug de simulation (quantité résiduelle après une vente) a été trouvé et corrigé dans le test,
    et vérifié absent du robot.

## 24 novembre 2026 — nuit (saisonnalité, carry trade, répétition générale)

47. **Bourse — la saisonnalité a perdu l'essentiel de sa force depuis sa publication.** Rendement moyen d'un jour de fin de mois :
    +0,136 % en 1950-1986 contre +0,054 % en 2002-2026 (−60 %). Écart novembre-avril / mai-octobre : 5 fois plus faible.
    Les stratégies perdent contre « toujours investi » : « Sell in May » +6,3 %/an contre +9,8 % depuis 2002 ; « fin de mois » −0,8 %/an
    (les frais d'entrée et de sortie mangent tout). **Écarté.** Un effet connu de tous finit par disparaître.
48. **Autres marchés — le carry trade sur devises ne rapporte presque rien et peut faire très mal.** Achat des 2 devises du G10 à taux haut,
    vente des 2 à taux bas, 2006-2026 : **+0,5 %/an**, perte max −37 % (2008 : −29 %), et −0,3 %/an depuis 2013. En plus, il n'est accessible
    au particulier qu'avec des CFD à effet de levier, que l'AMF déconseille. **Écarté.**
49. **Opérationnel — la répétition générale a trouvé un VRAI point bloquant** (`live/PROCEDURE_JOUR_J.md`) : en réalité, il y aura deux comptes
    séparés (PEA et Kraken) qui ne peuvent pas s'échanger d'argent sans casser le PEA (retrait avant 5 ans) ou déclencher l'impôt
    (vente de crypto en euros). Le rééquilibrage 70/30 du robot fictif est donc **impossible tel quel**. Solution : rééquilibrer
    uniquement avec les nouveaux versements mensuels. **Proposition (en attente de ton accord) :** adapter le robot fictif pour qu'il
    simule ces deux comptes séparés, afin que le test des 90 jours corresponde à la réalité. Autres points notés : suivi de l'ETF en euros,
    deuxième source pour la clôture d'ACWI (Yahoo a eu 1 jour de retard les 17, 20 et 23/11), formulaire 3916-bis chaque année.

## 25 novembre 2026 — nuit (deux comptes séparés, règle de Sahm, décisions en semaine)

50. **Opérationnel — avec deux comptes séparés, on gagne plus, mais le portefeuille devient surtout de la crypto.**
    De 2017-11 à aujourd'hui, 10 000 au départ, sans versement : un compte unique avec rééquilibrage (robot actuel) donne **53 829**, avec une perte max de −34 % ;
    deux comptes avec rééquilibrage par les seuls versements donnent **74 655**, avec une perte max de −36 %. Mais la part crypto (et stablecoin) dérive
    **jusqu'à 86 %** (77 % aujourd'hui) au lieu de rester vers 30 %. Avec 100 €/mois : 110 157 contre 82 334, et une part crypto qui va jusqu'à 83 %.
    Le gain vient du fait de laisser courir le gagnant (la crypto). La règle de tendance a limité les dégâts, mais c'était un pari
    concentré, et le risque de perte de parité du stablecoin (leçon 41) grandit avec cette part. **À décider : plafonner la part crypto**
    (par exemple à 40-50 %, en vendant l'excédent en euros une fois par an, ce qui est imposable) ou accepter la dérive. Test ajouté à la liste.
51. **Hors marché — la règle de Sahm est le premier signal macro qui réduit vraiment les krachs sans coûter de rendement depuis 2000.**
    Sortir des actions quand l'indicateur du chômage (calculé avec les chiffres de l'époque) atteint 0,50 : perte max **−34 % au lieu de −55 %**
    (elle a évité l'essentiel de 2008), avec un rendement de +8,1 %/an contre +8,0 % depuis 2000, mais +12,3 % contre +14,7 % en 1977-1999.
    Elle déclenche tard (le S&P 500 a souvent déjà perdu 8 à 21 %), et de fausses alertes existent (août 2024 : +23 % les 12 mois suivants).
    **Pas de changement pour l'instant** : il n'y a que 9 signaux en 50 ans, ce qui est trop peu pour s'y fier. Mais elle reste suivie dans la veille, et c'est une candidate
    sérieuse pour protéger le cœur. Bon point : un arbitrage À L'INTÉRIEUR d'un PEA n'est pas imposé.
52. **Crypto — décider en semaine seulement ne change presque rien.** Tous les jours : +32,2 %/an depuis 2021, perte max −53 %, 60 ordres ;
    du lundi au vendredi : +33,3 %, −48 %, 56 ordres ; une fois par semaine : +25,7 %. L'écart en faveur de la semaine est faible et
    probablement dû au hasard. **On garde la décision quotidienne**, mais une fois par semaine coûte cher : ne pas espacer.

## 26 novembre 2026 — nuit (plafond crypto, positions COT, ETF dividendes)

53. **Plafonner la crypto coûte du rendement, mais c'est une assurance que je recommande.** Montage à deux comptes, 2017-11 → aujourd'hui,
    10 000 au départ, net de TOUS les impôts : sans plafond **56 513** (crypto jusqu'à 86 % du total) ; plafond 50 % **52 748** (−7 %) ;
    40 % : 48 415 ; 30 % : 42 497. La perte max est la même partout (−36/−37 %), parce que la règle de tendance protège déjà des krachs de PRIX.
    **Mais elle ne protège pas** d'une faillite de plateforme (FTX, 2022), d'un piratage ou d'une perte de parité du stablecoin (leçon 41) :
    avec 77 % du patrimoine sur Kraken, ce risque devient énorme. **Proposition (en attente de ton accord) : plafond de 50 %**,
    vérifié chaque janvier ; l'excédent est vendu en euros (imposé) et versé sur le PEA. C'est −7 % de gain historique pour diviser par environ 1,5 à 2
    l'exposition à un risque qui ne se voit pas dans les backtests.
54. **Hors marché — les positions extrêmes des spéculateurs (COT) ne donnent pas de signal exploitable.** Depuis 2000 : quand les spéculateurs
    sont massivement acheteurs d'or (> 90/100), l'or a fait MIEUX ensuite (+8,4 % à 26 semaines contre +5,7 %), ce qui est l'inverse
    de la lecture « à contre-courant ». Seul indice cohérent : vente massive sur le S&P 500 (< 10) → +4,3 % à 12 semaines contre +3,0 %
    (76 % de cas positifs contre 68 %), mais il y a peu de cas indépendants. **Gardé comme information de la veille**, pas comme signal.
55. **Bourse — les ETF dividendes ont tous fait moins bien que le S&P 500.** VIG −0,6 point par an, SCHD −1,1, DVY −1,9, HDV −2,4, NOBL −2,7.
    Seul VIG a un peu limité la pire baisse (−47 % contre −55 %). DVY a fait pire (−63 %). En France, ils sont exclus du PEA et leurs dividendes sont imposés
    chaque année : **écartés.** Un dividende n'est pas un « bonus » : c'est une partie de la valeur de l'action qu'on vous verse (et qu'on vous impose).

## 27 novembre 2026 — nuit (d'un coup ou étalé, obligations en euros, source de clôture)

56. **Bourse — placer une somme d'un coup bat l'étalement environ 7 fois sur 10.** S&P 500, chaque mois de départ depuis 1976 :
    d'un coup contre étalé sur 12 mois : gagnant dans **72 %** des cas, avec un écart médian de +3,6 % à 1 an et +3,9 % à 5 ans. Sur 6 mois : 65 à 68 %, +1,8 à +2,0 %.
    Le prix à payer, c'est le regret : le pire cas est −29 % pour un départ en mai 2008. **Pour toi, ça change peu** : on investit ce qu'on gagne chaque mois,
    donc l'étalement se fait naturellement. Pour une grosse somme d'un coup, le choix rationnel est de tout placer, sauf si la peur du regret
    risque de te faire tout vendre au pire moment.
57. **Autres marchés — les obligations d'État en euros réduisent les pertes, mais coûtent environ 1 point de rendement par tranche de 10 %.**
    En euros (CW8.PA, l'ETF Monde éligible PEA, + EUNH.DE) : 0 % d'obligations : +11,2 %/an depuis 2017, perte max −34 % ; 20 % : +9,0 %, −28 % ;
    40 % : +6,7 %, −22 %. Le Sharpe ne s'améliore pas (0,77 → 0,73), et elles n'ont **pas** protégé en 2022 (−14 à −15 % pour tous).
    En plus, ces ETF ne sont pas éligibles au PEA. **Pour maximiser le profit : 0 %.** L'or (leçon 34) diversifiait mieux sur la période testée.
58. **Opérationnel — le « retard » de Yahoo était en partie une case vide, et parfois un jour férié.** Le 26/11 était Thanksgiving
    (bourse américaine fermée) : ACWI n'était pas en retard. Pour CW8.PA, la ligne du 26/11 est vide, mais la clôture (683,79 €) figure dans les
    métadonnées. Nouvelle fonction `yahoo_last_close` (4 cas testés) : elle récupère cette clôture seulement si la séance est terminée, jamais un cours
    en cours de séance. **Proposition (en attente de ton accord) :** l'utiliser en secours dans le robot pour l'ETF, et suivre le cœur avec **CW8.PA en euros**
    (l'ETF réel du futur PEA) plutôt qu'ACWI en dollars, en même temps que le passage aux deux comptes séparés.

## 28 novembre 2026 — nuit (France et Europe contre Monde, or en euros, blockchain)

59. **Bourse — privilégier la France ou l'Europe a coûté cher.** En euros, de fin 2009 à aujourd'hui : Monde (CW8, éligible PEA) **×7,12**,
    Europe ×3,73, CAC 40 ×3,52. La différence est stable sur les deux périodes (2010-2017 : +12,0 % contre +7,2 % ; 2018+ : +11,9 % contre +7,8 %).
    Même 30 % de CAC 40 coûte environ 1 point par an (×5,94). Le CAC 40 n'a même pas mieux résisté (perte max −38 % contre −34 %).
    **Pas de biais « maison » : 100 % Monde dans le PEA.** Limite : le Monde, c'est environ 70 % d'actions américaines, et cette période leur a été très favorable.
60. **Autres marchés — vu en euros, l'or reste une assurance, pas une source de profit garantie.** Avec 10 / 20 / 30 % d'or (Xetra-Gold) dans CW8,
    la perte max baisse **à chaque fois** (−34 % → −31 / −28 / −25 %). Le rendement dépend de la période : il coûte en 2010-2017
    (+12,0 % → +10,1 % avec 30 %, l'or ayant perdu 37 % de 2011 à 2013), mais il rapporte en 2018+ (+11,9 % → +12,8 %). La leçon 34 tient sur le risque,
    pas sur le profit. **La proposition des 10 % d'or reste optionnelle** : à prendre si tu veux moins de grosses baisses, pas pour gagner plus.
61. **Hors marché — l'activité de la blockchain Bitcoin n'annonce pas le prix de façon fiable.** Classés en 5 groupes selon leur variation sur 30 jours,
    les deux extrêmes (forte baisse et forte hausse d'activité) sont suivis des MEILLEURS rendements, ce qui n'est pas exploitable.
    Et l'effet s'inverse d'une période à l'autre pour la puissance de calcul (écart groupe 5 − groupe 1 à 90 jours : −13,9 % en 2016-2020, +10,6 % en 2021-2026).
    (Les seuils des groupes sont calculés sur toute la période, ce qui flatte plutôt le signal : il est donc encore plus faible qu'il n'y paraît.)
    **Gardé dans la veille comme information.** Aujourd'hui : transactions −19 % sur 30 jours, puissance de calcul −5 %.

## 29 novembre 2026 — nuit (jours fériés, altcoins choisis à l'époque, règle de Sahm sur 5 indices)

62. **Opérationnel — un calendrier des jours fériés (NYSE, Euronext Paris, 2026-2027) distingue « pas de séance » et « vrai retard ».**
    Thanksgiving (26/11) et les week-ends ne sont plus pris pour des pannes ; le vrai retard de Yahoo du 27/11 est détecté (« RETARD de 1 séance »).
    4 tests. Le calendrier est affiché dans la comparaison quotidienne. Les dates de 2027 sont à revérifier sur les sites des bourses chaque début d'année.
63. **Crypto — ajouter des altcoins choisis à l'époque n'apporte rien.** Satellite BTC/ETH + 10 % ou 20 % d'altcoins (paniers des premières
    cryptos de début 2018 et de début 2021, avec la règle Donchian) : depuis 2018, ×15,30 sans altcoins, ×13,75 (10 %) et ×12,23 (20 %) ;
    depuis 2021 : ×5,18, ×5,12, ×5,03. La perte max baisse un peu (−53 % → −47 %), mais le rendement baisse aussi. **On reste sur BTC + ETH.**
    Les altcoins « qui ont marché » (SOL…) ne se voient qu'avec le recul.
64. **Hors marché — la règle de Sahm réduit la perte max sur les 5 indices testés, pour environ 1 point de rendement par an.**
    S&P 500 −57 % → −34 % (+9,0 % → +8,2 %/an) ; Nasdaq 100 −83 % → −71 % ; petites capitalisations US −60 % → −48 % ;
    hors États-Unis −61 % → −43 % (et rendement en HAUSSE, +6,3 % → +7,1 %) ; Monde −56 % → −35 %. Le résultat est donc solide d'un indice à l'autre.
    Mais il reste peu de signaux (3 à 9 par indice) : c'est une **assurance contre les grandes récessions**, payée environ 1 point par an.
    (Cours sans dividendes : cela favorise légèrement la version avec cash rémunéré.) **Proposition (en attente de ton accord) :**
    l'appliquer à l'ETF du PEA, où vendre et racheter n'est pas imposé, si tu préfères moins de grosses baisses à un peu plus de rendement.

## 30 novembre 2026 — nuit (marchés « à la mode », plusieurs durées combinées, déclaration fiscale)

65. **Radar — les marchés « à fort potentiel » ont presque tous déçu, et certains ont été désastreux.** En achat-conservation depuis leur lancement :
    uranium −5,0 %/an (perte max **−94 %**), solaire −8,5 %/an (**−95 %**), cuivre +1,9 %, Inde +5,7 %, argent +5,2 %, Brésil +6,0 %, tous sous
    l'ETF monde (+8 à +11 %/an). Les exceptions (défense US, semi-conducteurs, biotech, ARK) ont battu l'ETF monde, mais avec des pertes max de −60 à −86 %,
    et je les ai choisies en connaissant leur célébrité (biais du recul). Après une année à +50 %, la suite est imprévisible (de −10 % à +27 % en médiane).
    La règle de tendance réduit toujours les pertes max (uranium −94 % → −67 %, solaire −95 % → −69 %) mais ne fait pas des mauvais marchés de bons placements.
    **Écarté : une « histoire » séduisante n'est pas un rendement.**
66. **Crypto — combiner plusieurs durées de moyenne ne fait pas mieux que la SMA150 seule, et multiplie les ordres.** Portefeuille complet, 2021+ :
    SMA150 ±3 % +19,1 %/an (Sharpe 1,02, 60 ordres) ; vote 50/100/150/200 j +18,8 % (1,03, **316 ordres**) ; vote 100/150/200 j +18,6 % (171 ordres) ;
    Donchian +15,4 % (1 057 ordres). **On garde la SMA150 avec zone de 3 %** : même résultat, 5 fois moins d'ordres.
67. **Opérationnel — la déclaration crypto est prête à être calculée** (`live/fiscal.py`, 3 tests). Formule officielle du 2086 (fraction du prix total
    d'acquisition), exemple vérifié à la main (cessions de 500 € puis 600 € → plus-values de 250 € et 350 €), seuil de 305 € et rappel du 3916-bis.
    Avec la stratégie actuelle (sortie en stablecoin), l'année fictive donne **0 cession imposable**, mais le 3916-bis reste obligatoire.

## 1er décembre 2026 — nuit (ETF Monde du PEA, taille de la crypto, revue de sécurité)

68. **Bourse — entre ETF Monde éligibles au PEA, l'écart est faible mais réel.** Sur la période commune (mars 2025 → novembre 2026, courte) :
    iShares MSCI World Swap PEA (WPEA) +13,23 %/an ; Amundi CW8 +13,00 % ; Amundi PEA Monde (EWLD) +12,98 % ; DCAM +12,91 %. Un écart de 0,24 point par an
    coûte environ 4 900 € sur 30 ans pour 10 000 € placés (à 7 %/an). La période est trop courte pour trancher (écarts de 0,1 à 0,3 point = bruit possible) :
    **choix final le jour J**, sur la base des frais officiels de chaque fiche et d'au moins 3 ans d'écart de suivi. Le robot pourra suivre l'ETF choisi.
69. **Crypto — la part de 30 % est proche du meilleur compromis.** Avec la règle de tendance, depuis 2021 : 0 % de crypto +10,8 %/an (Sharpe 0,72) ;
    10 % +13,7 % (0,89) ; 20 % +16,5 % (1,00) ; **30 % +19,1 % (1,03)** ; 40 % +21,6 % (1,02) ; 50 % +23,9 % (0,99). La perte max bouge à peine (−34 % → −37 %),
    grâce à la règle de tendance. Le rendement ajusté du risque plafonne vers 30-40 %. Au-delà, on gagne plus en théorie, mais on parie davantage sur
    une seule plateforme et sur un seul stablecoin (leçons 41 et 53). **On garde 30 %.**
70. **Opérationnel — la revue de sécurité du module réel a trouvé 3 vrais défauts, corrigés et testés :**
    (1) le coupe-circuit ne se serait **jamais déclenché** si le plus haut du compte n'était pas saisi à la main : il est maintenant mémorisé
    automatiquement ; (2) un `holdings.json` incohérent (valeur négative ou manquante) n'était pas refusé : il bloque maintenant tout ordre ;
    (3) relancer la proposition sans mettre à jour les positions pouvait faire valider deux fois le même ordre : c'est maintenant signalé
    (« POSSIBLE DOUBLON »). 3 nouveaux tests (30 au total). La stratégie ne change pas : ce sont des garde-fous qui marchent enfin comme prévu.

## 2 décembre 2026 — nuit (coûts Kraken, momentum sur grandes actions, taux et euro/dollar)

71. **Crypto — sur Kraken, pour nos montants, le coût est presque entièrement fait des frais.** Carnet d'ordres public, ordres de 75 à 500 € :
    écart achat/vente et glissement quasi nuls sur BTC/EUR, ETH/EUR, BTC/USDC, ETH/USDC (0,000 % à 0,016 %). **Exception : BTC/EURC, écart de 0,16 %**,
    15 fois plus que BTC/USDC. L'API publique ne donne pas les frais : avec 0,25 % à 0,40 % (Kraken Pro, à vérifier sur la grille officielle), un aller
    simple coûte 0,25 % à 0,48 %, donc un peu plus que les 0,20 % des backtests. La leçon 6 montre que la stratégie le supporte (0,5 % : +37,4 % au lieu de +40,5 %/an).
    **Conséquences pratiques :** (1) toujours passer par Kraken Pro, jamais par l'achat « simple » (environ 1 %) ; (2) sortir vers **USDC** (paire liquide),
    puis convertir une partie en EURC seulement si on veut répartir le refuge (proposition de la leçon 41), en sachant que cela ajoute des frais.
72. **Bourse — le momentum sur les grandes actions ne passe pas l'examen du biais du survivant.** Les ~90 géants ACTUELS à poids égaux battent le S&P 500
    de +7,2 points par an en 2006-2015 (+14,3 % contre +7,1 %) : ce n'est pas une stratégie, c'est le recul (ces entreprises sont dans la liste PARCE QU'elles
    ont réussi). À biais égal, le momentum ajoute seulement +2,1 / +1,8 points par an (top 10), et −1,8 / +0,9 point (top 20), avec un Sharpe 2016+ plus faible
    (0,85 contre 1,03). Avec des actions américaines (hors PEA) et une rotation mensuelle imposée chaque année, ça disparaît. **Écarté.**
    Pour aller plus loin, il faudrait la composition historique de l'indice (données payantes).
73. **Hors marché — les écarts de taux n'annoncent pas l'euro/dollar, mais le dollar AMORTIT les krachs pour un investisseur en euros.**
    Corrélation entre la variation de l'écart de taux US − zone euro et l'euro/dollar à 3 mois : +0,10 (−0,03 depuis 2015), ce qui revient à rien. En revanche,
    l'ETF monde vu en euros depuis 2008 : +10,2 %/an et perte max **−46 %**, contre +8,1 % et −56 % en dollars. Le dollar monte souvent quand les actions
    chutent (corrélation −0,16). **Conséquence : éviter les ETF « couverts en euros »**, qui retirent cet amortisseur. CW8 (non couvert) le garde.
    Point de suivi : le robot fictif est en dollars ; le réel sera en euros (déjà noté dans le passage aux deux comptes).

## 3 décembre 2026 — nuit (revue de sécurité du robot fictif, frais réels, inflation)

74. **Opérationnel — la revue de sécurité du robot fictif a trouvé 2 défauts qui auraient pu fausser le test des 90 jours, corrigés et testés :**
    (1) un cours manquant ou nul aurait produit un capital « nan » ENREGISTRÉ dans l'historique : la journée est maintenant annulée proprement (rien d'écrit,
    nouvel essai la nuit suivante) ; (2) l'état « exécuté aujourd'hui » était écrit AVANT le journal et l'historique, et sans protection contre une coupure.
    Désormais, l'état est écrit en dernier, de façon atomique (fichier temporaire puis renommage). 2 tests (32 au total). Stratégie inchangée.
75. **Crypto — avec les frais réels de Kraken Pro, le robot garde presque tout son résultat.** Depuis 2018-07 : ×5,66 avec 0,20 % de frais, ×5,64 avec 0,25 %,
    ×5,57 avec 0,40 %, ×5,53 en sortant vers EURC (0,48 %) ; **×5,24 avec l'achat « simple » de l'application (environ 1,1 %)**, soit environ 7 % de capital perdu en 8 ans.
    Règle confirmée : Kraken Pro, ordres limités quand c'est possible, sortie vers USDC.
76. **Autres marchés — en inflation forte (≥ 4 %), presque rien ne protège ; l'or un peu.** Rendement médian des 12 mois suivants, 2006-2026 :
    actions US +1 % (contre +15 à +16 % en inflation normale) ; obligations d'État −2 % ; obligations indexées −1 % ; matières premières −2 % ;
    immobilier −9 % ; **or +5 %** ; Bitcoin +5 % (depuis 2014). Seulement 40 mois, concentrés en 2008 et en 2021-2023 : peu d'épisodes indépendants.
    **Information du jour : l'inflation américaine connue est à 4,0 %**, à la limite de ce régime (ajoutée à la veille). Ça ne change aucune règle
    (aucun signal testé ne justifie d'agir), mais ça renforce l'intérêt de l'or comme petite assurance (proposition optionnelle des 10 %).
    L'historique de l'or avant 2000 (test « période défavorable ») n'est pas disponible gratuitement : test abandonné, et c'est noté.

## 4 décembre 2026 — nuit (alertes, inflation et tendance, achat progressif)

77. **Opérationnel — un résumé d'alertes s'affiche désormais en tête du rapport de nuit** (`alertes.py`, 4 tests) : coupe-circuit, désaccord entre le robot fictif et Kraken,
    retard de données plusieurs nuits de suite, nuit manquée, et mouvement crypto de plus de 8 % (information). Sa mémoire est enregistrée dans le dépôt, pour que
    le compte des retards survive d'une nuit à l'autre. Première alerte réelle ce soir : **BTC −10 % en un jour**. La règle avait déjà mis le robot en cash : rien à faire.
78. **Autres marchés — en inflation forte, la règle de tendance a protégé partout, mais elle coûte le reste du temps.** 2006-2026, rendement annualisé pendant
    les jours d'inflation ≥ 4 % (16 % du temps) : actions US −10,2 % en achat-conservation contre **+2,3 %** avec la tendance ; or −7,0 % contre +4,7 % ; matières premières
    −9,0 % contre +9,1 % ; obligations +1,0 % contre +4,5 % ; immobilier −13,4 % contre −11,7 %. Le reste du temps, la tendance coûte (actions +15,5 % contre +10,9 %).
    **Idée à tester (pas une règle) :** n'appliquer la tendance aux actions QUE quand l'inflation connue dépasse 4 %. Mais il n'y a que 2 épisodes (2008, 2021-2023),
    ce qui fait un gros risque de surapprentissage. Aujourd'hui, l'inflation est à 4,1 %.
79. **Crypto — racheter progressivement n'aide pas de façon fiable.** D'un coup : +73,5 % / +31,8 %/an (2018-2020 / 2021+), 60 ordres ; en 3 jours : +80,2 % / +30,4 %,
    116 ordres ; en 10 jours : +75,7 % / +27,4 %, 300 ordres. C'est mieux dans une période, moins bien dans l'autre, avec 2 à 5 fois plus d'ordres. **On garde l'achat d'un coup.**

## 5 décembre 2026 — nuit (chutes brutales de BTC, tendance conditionnelle à l'inflation, rapprochement)

80. **Crypto — après une chute de plus de 10 % en un jour, BTC fait pile ou face.** 35 épisodes depuis 2014 (dont celui d'hier : BTC −14 %, ETH −12 %) :
    médiane +2 % à 30 jours et +1 % à 90 jours, contre +3 % et +8 % pour un jour quelconque, avec une hausse dans 49 à 51 % des cas. **Pas d'effet « acheter la chute ».**
    La règle de tendance n'était déjà en cash que dans 43 % de ces cas : elle ne protège pas des chutes brutales d'un jour, mais des longues baisses.
    Cette fois, elle était en cash depuis le premier jour. **Depuis le 12/11 : robot −1,8 %, BTC+ETH gardés sans rien faire −34,9 %.**
81. **Autres marchés — la meilleure idée « hors crypto » trouvée jusqu'ici : la tendance appliquée aux actions SEULEMENT quand l'inflation connue dépasse 4 %.**
    S&P 500 1951-2026 (cours seuls, cash à 0 % pour toutes les variantes, ce qui défavorise plutôt les versions qui sortent) : toujours investi +8,2 / +6,9 / +5,8 / +11,6 %/an
    (1951-69 / 1970-89 / 1990-2009 / 2010-26), perte max −57 % ; tendance tout le temps +6,6 / +7,0 / +6,5 / +7,1 %, −29 % ; **tendance conditionnelle +8,1 / +7,9 /
    +7,9 / +11,4 %, −49 %**, 43 ordres en 75 ans. Elle fait aussi bien ou mieux que l'achat-conservation sur chaque période, et le résultat tient pour TOUS les seuils
    de 3 % à 5 %, avec une perte max de −41 % à −49 %. Elle convient au PEA, où les arbitrages ne sont pas imposés. **Proposition (en attente de ton accord), à combiner avec la règle de Sahm
    (leçon 64) dans un test commun avant toute mise en place.** Aujourd'hui, l'inflation est à 4,1 % (règle active) : le S&P 500 en dollars est 3,3 % sous sa moyenne (sortie),
    mais **l'ETF du PEA en euros (CW8) est 3,3 % au-dessus** grâce au dollar : appliquée au PEA, la règle resterait investie. Il faut l'appliquer à l'actif réellement détenu.
82. **Opérationnel — rapprochement automatique relevé Kraken / journal** (`live/rapprochement.py`, 3 tests) : il détecte un ordre absent du relevé, un mouvement inconnu,
    et une exécution partielle. Le format exact du relevé Kraken est à vérifier sur un vrai export le jour J.

## 6 décembre 2026 — nuit (protection du cœur, fiche jour J, BTC ou ETH)

83. **Autres marchés — le test décisif rejette la protection du PEA, au moins pour l'instant.** Sur le S&P 500 1961-2026, la tendance quand l'inflation dépasse 4 % (A)
    fait au moins aussi bien que l'achat-conservation dans chaque période, que le cash soit rémunéré ou non (1970-1989 : +11,0 % ou +7,9 % contre +6,9 %). La règle de Sahm (B),
    elle, coûte cher dans les années 1970-1980 (+5,2 % contre +6,9 %), et A+B aussi. **Mais sur l'ETF RÉEL du PEA (CW8, en euros) depuis 2018 : A −3,1 points par an,
    B −4,8 points, A+B −7,8 points, et AUCUNE amélioration de la perte max** (−34 % partout : le krach de 2020 a été trop rapide pour être évité). L'épisode d'inflation de 2022
    a fait sortir puis rentrer la tendance au mauvais moment. **Conclusion : je retire la proposition « règle de Sahm sur le PEA »**, et je ne propose pas A non plus.
    Le cœur reste investi en permanence. Ces deux règles restent dans la veille. (Leçon de méthode : un résultat solide sur 70 ans de S&P 500 peut échouer
    sur l'actif réellement détenu. Il faut toujours tester sur cet actif-là.)
84. **Opérationnel — fiche jour J d'une page** (`live/FICHE_JOUR_J.md`) : le montage, ce qui se passe chaque nuit, que faire quand un ordre est proposé,
    le rapprochement du dimanche, la conduite à tenir pour chaque alerte, les obligations annuelles et les 3 règles d'or.
85. **Crypto — choisir entre BTC et ETH selon leur force relative fait moins bien partout.** 50/50 (actuel) : +73,5 % / +31,7 %/an, perte max −53 %, 60 ordres ;
    « le plus fort » sur 60/90/180 jours : +52 à +62 % / +20 à +24 %, perte max −64 %, 160 à 220 ordres. Concentrer sur un seul actif augmente le risque sans payer. **On garde 50/50.**

## 7 décembre 2026 — nuit (retour à l'achat après le krach, or ou obligations selon l'inflation, replis dans la tendance)

86. **Crypto (information) — après le krach, le robot ne rachètera qu'après une vraie remontée, pas sur une simple stabilisation.** Seuil d'achat aujourd'hui :
    BTC 74 563 $ (prix 46 386 $), ETH 2 243 $ (prix 1 431 $). Le seuil baisse avec le temps (90 jours : environ 56 000 à 62 000 $ pour BTC), mais un prix plat
    ne le franchit jamais. Avec une remontée régulière de +2 % par semaine, le rachat arriverait vers le **8-13 mars 2027** ; avec une baisse de 1 % par semaine, pas avant 4 mois.
    C'est le prix de la protection : on rachète toujours plus haut que le creux.
87. **Autres marchés — « or si l'inflation accélère, sinon obligations » ne bat pas un simple 50/50.** 2005-2015 : +4,0 %/an contre +7,2 % (50/50) ; 2016+ : +7,2 % contre +6,5 %,
    mais avec un Sharpe plus faible (0,57 contre 0,69) et une perte max plus forte (−31 % contre −22 %). **Écarté.** (Signal actuel : l'inflation accélère.)
88. **Radar — acheter les replis dans une tendance haussière fait perdre de l'argent sur les ETF multi-actifs.** 6 ETF, 2007-2026 : achat-conservation +3,5 % / +9,7 %/an
    (Sharpe 0,88) ; tendance seule +1,9 % / +4,5 % ; **replis dans la tendance −0,2 % / +1,7 %, avec 2 212 ordres**. Les frais et les entrées et sorties fréquentes mangent tout.
    **Écarté.** Confirme les leçons 37, 44 et 65 : sur les ETF diversifiés, le trading actif ne bat pas la simple détention.

## 8 décembre 2026 — nuit (coût du rachat, hash ribbons, carte des idées)

89. **Crypto — le coût d'attendre la tendance : en moyenne +25 % (BTC) et +36 % (ETH) de remontée « ratée » entre le creux et le rachat, en environ 1 mois.**
    C'est le prix normal de la protection. Après les grandes baisses, le rachat reste souvent BIEN moins cher que la vente : BTC vendu en décembre 2021, racheté en janvier 2023
    58 % moins cher ; ETH 2018 → 2019 : −78 %. Mais sur l'ensemble des sorties, le rachat est plus cher 10 fois sur 14 (BTC) : ce sont les faux signaux (leçon 18).
    À savoir pour tenir psychologiquement : **le robot rachètera toujours après le creux, jamais au creux.**
90. **Hors marché — les « hash ribbons » (fin de capitulation des mineurs) ne marchent plus depuis leur publication.** Signaux 2020+ : médiane +10 % à 180 jours, contre +26 % pour
    un jour quelconque. 2025-2026 : 7 signaux sur 9 suivis d'une baisse à 180 jours. Typique d'un indicateur popularisé (leçon 47). **Écarté.** (Une capitulation est en cours aujourd'hui.)
91. **Synthèse — `CARTE_DES_IDEES.md` :** ce qui a passé tous les tests (PEA monde, crypto avec tendance et stablecoin, part d'environ 30 %), ce qui sert d'assurance (or),
    ce qui fait perdre (courir après ce qui monte, acheter ce qui baisse, produits à revenu, signaux macro), et les 5 pièges qui ont produit de faux bons résultats.

## 9 décembre 2026 — nuit (création de stablecoins, pire scénario de la règle, pays européens)

92. **Hors marché — la création de stablecoins n'annonce pas BTC de façon nette (test indicatif : 1 an de données gratuites seulement).** Création faible sur 30 jours :
    BTC −5,3 % les 30 jours suivants ; moyenne ou forte : −0,7 %. Corrélation +0,16, avec environ 10 cas indépendants : pas de conclusion possible. Information de la veille :
    l'offre USDT+USDC a **baissé** sur un an (264 → 241 milliards $), ce qui veut dire que de l'argent sort de la crypto. Un historique complet demanderait une nouvelle source (DefiLlama),
    avec un accès réseau à demander en journée.
93. **Crypto — le pire passage de la règle depuis 2018, c'est MAINTENANT : −20 % sur 2 ans pour la part crypto** (jusqu'au 08/12/2026), contre −57 % pour BTC+ETH gardés.
    La règle ne perd sur 2 ans que dans 5 % des périodes. Simulation de 2 000 marchés sans tendance de 2 ans : règle −22 % en médiane, −62 % pour les 5 % pires ;
    garder −32 % et −83 %, avec environ 6 allers-retours. **Le vrai risque de la stratégie, c'est un long marché sans direction : jusqu'à −15 à −19 % sur le portefeuille complet**
    (30 % de crypto), avant que la prochaine grande tendance ne rattrape. À accepter d'avance.
94. **Bourse — choisir les pays européens les plus dynamiques ne rapporte rien.** 10 ETF pays (pas de biais du survivant), 1999-2026 : poids égaux +4,1 % / +8,3 %/an ;
    top 3 en momentum +3,9 % / +8,7 % ; top 5 +3,4 % / +8,1 % ; momentum 6 mois +4,6 % / +7,4 %. Les écarts sont du bruit, et la perte max reste autour de −65 % partout.
    **Écarté, y compris pour le PEA.** (Rappel de la leçon 59 : l'Europe entière a fait moins bien que le Monde.)

## 10 décembre 2026 — nuit (coupe-circuit, immobilier coté, routine de nuit)

95. **Risque — le coupe-circuit à −35 % est bien placé, à condition de savoir ce qu'il fait.** Pire recul historique du portefeuille du robot (2018 → aujourd'hui) : −35 % ;
    krach de type 2008 (crypto en cash) : −40 %. Sur 2 000 périodes de 3 ans : probabilité d'atteindre −25 % = 38 %, −30 % = 25 %, **−35 % = 16 %**, −40 % = 8 %.
    Un seuil à −25 % arrêterait le robot « pour rien » plus d'une fois sur trois. **On garde −35 %.** Point de procédure ajouté : le coupe-circuit ne VEND rien ; il fige le robot
    pour une décision à froid. Si rien n'est cassé, la décision par défaut est de relancer, car rester figé ferait rater le rachat de la crypto après un krach (leçon 89).
96. **Autres marchés — l'immobilier coté n'apporte rien au cœur Monde, en euros.** IWDP (immobilier des pays développés) dans CW8 : 0 % → +12,1 %/an depuis 2018 ;
    10 % → +11,3 % ; 20 % → +10,4 %, avec une perte max identique (−34/−35 %). Corrélation avec le Monde : +0,54 (pas un vrai diversifiant), et le Monde contient déjà de l'immobilier.
    En plus, il n'est pas éligible au PEA. **Écarté.**
97. **Opérationnel — une seule commande pour toute la nuit : `python3 trading/nuit.py`** (2 tests). Les étapes tournent dans l'ordre ; le robot fictif est « bloquant »
    (s'il échoue, rien d'autre ne tourne sur des données incohérentes) ; un échec non bloquant est signalé, sans arrêter le reste. Moins d'oublis possibles le jour où tout sera réel.

## 11 décembre 2026 — nuit (peur prolongée, sauvegarde, au-delà du PEA)

98. **Crypto (information) — une peur extrême prolongée ne dit rien de fiable : 4 épisodes seulement depuis 2018.** Au 20e jour sous 15/100 : 2020 +67 % à 180 jours,
    2022 −42 % et −17 %, 2026 +19 %. La médiane (+1 % à 180 jours) est même sous celle d'un jour quelconque (+17 %). Aujourd'hui : 11 jours de suite sous 15/100.
    **Pas de signal, la règle de tendance décide seule.**
99. **Opérationnel — sauvegarde vérifiable de l'état du robot** (`sauvegarde.py`, 3 tests) : une archive avec empreinte SHA-256 (positions, journal, historique, leçons,
    mémoire du module réel), et une vérification qui détecte une archive modifiée ou incomplète. Les archives ne vont pas sur GitHub : **une fois par mois, l'utilisateur
    télécharge la dernière** (je la lui enverrai le premier dimanche de chaque mois).
100. **Fiscalité — au-delà du plafond du PEA, les frais comptent plus que l'enveloppe.** 10 000 € à 7 %/an brut, net de tout impôt au retrait : à 10 ans,
    assurance-vie (0,5 % de frais) 16 903 € contre compte-titres 16 770 € ; **à 20 ans, compte-titres 30 088 € contre assurance-vie 29 174 €** ; à 30 ans, 56 286 € contre 52 132 €
    (47 861 € avec 0,8 % de frais). Le PEA reste loin devant (64 749 € à 30 ans). Règle pratique : **1) PEA jusqu'au plafond ; 2) au-delà, pour un placement très long sur un
    seul ETF, un compte-titres sans frais bat une assurance-vie à 0,5 % de frais ; l'assurance-vie se justifie pour 8 à 15 ans ou pour la succession.** (Règles fiscales à vérifier.)

## 12 décembre 2026 — nuit (DAY TRADING : heures, cassure d'ouverture, retour au VWAP)

101. **Day trading — le coût est l'ennemi n°1.** À 0,11 % par ordre (frais Binance + demi-écart), 5 ordres par jour coûtent **201 % du capital par an**,
     et 20 ordres par jour **803 %**. Une stratégie intraday doit donc trader PEU, ou avoir un avantage énorme par ordre. Bug trouvé et corrigé au passage :
     le bilan d'une sous-période ne repartait pas de 1 (BTC 2024-2026 affiché +52,6 %/an au lieu de **+3,6 %/an**) ; un test le vérifie maintenant.
102. **Les « bonnes heures » de BTC ne se répètent pas.** Corrélation entre le rendement moyen de chaque heure en 2018-2023 et en 2024-2026 : **+0,04**
     (c'est-à-dire rien). La stratégie « investi seulement aux heures qui montaient avant » fait **−98 % en 2024-2026** (10 760 ordres). **Écarté.**
103. **Cassure d'ouverture (ouverture de Wall Street) sur BTC : un petit avantage réel, mais les frais le dévorent.** Avant frais, fourchette de 30 min, achat seulement :
     +22,2 %/an en 2018-2023, puis seulement +4,9 % en 2024-2026 (l'effet s'use). Après frais : **−15 % / −26 %/an**. Toutes les variantes perdent (15/30/60 min,
     avec ou sans vente à découvert). **Écarté** (il resterait à tester avec des frais « maker » beaucoup plus bas, si une plateforme le permet).
104. **Retour à la moyenne de la journée (VWAP) : la première piste intraday positive.** Acheter quand BTC tombe à 2 écarts-types sous son VWAP du jour, revendre
     au retour au VWAP ou en fin de journée : **+1,1 %/an (2018-2023) et +7,1 %/an (2024-2026) APRÈS frais, perte max −6 %**, contre BTC gardé +3,6 %/an et −67 %.
     Robustesse : positif pour k = 2 et 2,5 sur les deux périodes, négatif pour 1,5, nul pour 3 (une zone, pas un point isolé). **Limite majeure : peu de trades**
     (environ 17 par an), donc beaucoup de hasard possible et un usage trop rare pour « du day trading ». À approfondir avant la compétition.

## 13 décembre 2026 — nuit (DAY TRADING : confirmation du VWAP, momentum intraday, seuil de frais ; stratégie de compétition figée)

105. **Le retour au VWAP se confirme, mais modestement, et il trade très peu.** Après frais (0,11 %), 2018-2023 / 2024-2026 :
     BTC k=2 +1,1 % / +7,1 %/an (perte max −6 %) ; BTC k=2,25 +4,6 % / +5,1 % ; ETH k=2 +7,2 % / +0,9 % ; **BTC+ETH (moitié chacun) k=2 +4,6 % / +4,2 %/an, perte max −9 %,
     0,36 trade par semaine**. Le filtre de tendance quotidienne n'aide pas (BTC k=2 : +0,2 % / +3,2 %). C'est positif sur toute la zone k = 2 à 2,5 pour BTC, mais
     seulement 0,05 à 0,4 trade par semaine : c'est plus du « trading d'opportunité » que du day trading.
106. **Le momentum intraday publié pour les actions n'existe pas sur BTC.** Le signe du début de séance (nuit + 9h30-10h New York) ne prédit pas la dernière demi-heure :
     même signe dans 51,3 % puis 50,1 % des jours (corrélation −0,004 puis −0,034). La stratégie fait **−42 / −45 %/an après frais** (−16 / −21 % même avec des frais « maker »). **Écarté.**
107. **Seuil de frais : le day trading « fréquent » ne survit même pas à des frais quasi nuls.** BTC 2024-2026, rendement par an selon les frais par ordre (0 / 0,02 / 0,04 / 0,075 / 0,11 %) :
     cassure d'ouverture +4,9 / −1,6 / −7,7 / −17,6 / −26,3 % (321 ordres/an) ; VWAP k=1,5 +5,2 / +3,8 / +2,4 / +0,1 / −2,2 % (66 ordres/an) ;
     **VWAP k=2 +9,1 / +8,7 / +8,4 / +7,7 / +7,1 % (17 ordres/an)**. Règle générale confirmée : en intraday, **plus une stratégie trade, plus elle perd**.
108. **Stratégie de compétition FIGÉE le 13/12/2026** (`daytrading/strategie_competition.py`, Pine dans `tradingview/daytrading_vwap_retour.pine`) : retour au VWAP sur BTC/USDT 15 min, k=2,
     achat seulement, sortie au VWAP ou en fin de journée UTC. Le rejeu jour par jour a été vérifié identique au backtest complet (novembre 2026 : +3,3 %, 2 trades).
     **Prévision honnête :** elle ne tradera probablement que 0 à 2 fois en 4 semaines. Elle peut donc finir proche de 0 %, et derrière BTC gardé si BTC monte.
     Elle ne respecte pas la règle « plusieurs trades par semaine » que j'avais écrite : les tests montrent que trader souvent fait perdre. Je préfère le dire que tricher avec une stratégie perdante.

## 14 décembre 2026 — nuit (DAY TRADING : VWAP en 5 min et année par année, rebond après chute, cassure de Williams)

109. **La stratégie de compétition est plus fragile que je ne le pensais : elle tient surtout du hasard.** Retour au VWAP k=2, année par année après frais :
     2018 +11,9 %, 2019 +0,1 %, **2020 −15,7 %**, 2021 +35,9 %, **2022 −17,4 %**, 2023 +0,7 %, 2024 +18,2 %, 2025 −1,6 %, 2026 +5,2 %, avec seulement 7 à 18 trades par an.
     Elle gagne 5 années sur 9 : la moyenne est légèrement positive, mais quelques trades décident de l'année. Sur 4 semaines de compétition, le résultat sera presque du pur hasard.
     Je le dis maintenant, avant le premier classement, et la stratégie reste figée (règle de la compétition).
110. **Le retour au VWAP en 5 minutes ne fait pas mieux.** 2022-2023 / 2024-2026 : en 15 min, k=2 −8,8 % / +7,1 % ; en 5 min, k=2 −12,7 % / −2,1 %, et k=2,5 −0,1 % / +10,0 %.
     Les résultats sautent d'un réglage à l'autre : pas de zone stable. **Pas d'amélioration retenue.**
111. **Rebond après une chute brutale : la piste intraday la plus solide jusqu'ici.** Après une bougie de 15 min à −3 % ou pire, acheter à l'ouverture suivante et revendre 1 à 4 h plus tard.
     BTC −3 % : **+5,8 à +6,9 %/an (2018-2023) et +7,4 à +9,1 %/an (2024-2026), perte max −2 à −5 %**, gain moyen par trade d'environ +2 % avant frais. BTC −4 % : positif sur les deux périodes.
     ETH −3 % : +14 à +20 % puis +4 à +8 %/an. BTC et ETH à −2 % : nul ou négatif (trop de signaux). Ça tient pour les 3 durées et pour les seuils de 3 et 4 %, donc c'est une vraie zone.
     **Réserves :** peu de trades (environ 4 par an sur BTC) ; et pendant une cascade de liquidations, l'écart achat/vente et le glissement sont BIEN plus grands que les 0,01 %
     utilisés ici : à tester avec un coût de crise réaliste avant d'y croire.
112. **Cassure de volatilité (Larry Williams) : excellente avant 2024, perdante après frais depuis.** 2018-2023 / 2024-2026 : BTC x=0,5 +28,8 % / −7,4 % ; ETH x=0,5 +43,1 % / −10,0 % ;
     seule ETH x=0,7 reste positive (+53,1 % / +7,0 %, perte max −20 %). Avant frais 2024-2026 : +12 à +31 %/an, mais 270 à 590 trades coûtent 30 à 65 points par an.
     Typique d'un effet qui s'use, et que les frais finissent d'achever. **Écarté**, sauf la variante ETH x=0,7, à surveiller.

## 15 décembre 2026 — nuit (DAY TRADING : coût réel d'une entrée en crise, rebond « au calme », stratégie open source freqtrade)

113. **Le rebond après chute NE résiste PAS au coût réel de l'exécution en crise.** Mesuré minute par minute sur Binance : dans la PREMIÈRE minute après le signal,
     le prix bouge en médiane de **0,88 % (BTC) et 1,01 % (ETH)**, et jusqu'à 1,8-2,1 % une fois sur dix. Avec ce glissement (demi-amplitude) en plus des frais,
     le gain moyen par trade tombe de +0,74 % à **−0,02 % (BTC)** et de +0,64 % à **−0,14 % (ETH)**. Années 2018-2022 : toutes négatives ou presque.
     BTC+ETH : −5,7 %/an (2018-2023), +3,1 %/an (2024-2026). **Leçon de méthode majeure : en day trading, un backtest avec un écart de 0,01 % ment complètement
     dès qu'on trade pendant les mouvements brutaux.** La leçon 111 est donc largement annulée.
114. **Attendre le calme (première bougie de 5 min en hausse) divise le coût d'entrée par deux, mais l'échantillon est trop petit pour conclure.**
     BTC 2022-2026 : amplitude d'entrée médiane 0,49 % (contre 0,88 %), gain net moyen **+0,41 % par trade**, 48 % de gagnants, **+10,3 % au total en 25 trades**
     (BTC gardé : −1 % sur la période) ; 2022 −2,9 %, puis +1 à +4 % par an. C'est prometteur, mais avec 25 trades, un seul gros trade change tout. À suivre, pas à miser.
115. **Une stratégie open source « populaire » (Strategy001 de freqtrade, règles réécrites) est une machine à perdre, alors qu'elle gagne 84 % de ses trades.**
     5 min, 2022-2026 : BTC −19,2 %/an AVANT frais, **−41,5 %/an après** (perte max −93 %, 147 trades/an) ; ETH −56,9 %/an (perte max −99 %), avec 84-85 % de trades gagnants.
     Le piège classique : beaucoup de petits gains (objectifs de 1 à 5 %) et quelques grosses pertes (stop à −10 %), plus les frais. **Un fort taux de réussite ne veut rien dire**
     sans le gain moyen et la perte moyenne. Les stratégies partagées en ligne sont souvent réglées sur le passé (« hyperopt ») : à rejouer toujours avant d'y croire. **Écarté.**

## 16 décembre 2026 — nuit (DAY TRADING : coût réel de la stratégie de compétition, UniversalMACD, Supertrend)

116. **Ma stratégie de compétition n'a presque plus d'avantage une fois le vrai coût d'entrée compté.** Retour au VWAP k=2, 98 trades 2018-2026 : amplitude de la 1re minute
     d'entrée de 0,45 % en médiane (1,69 % une fois sur dix). Gain moyen par trade : brut +0,63 %, net avec un écart de 0,01 % +0,41 %, **net avec le coût réel +0,04 %**.
     Total 2018-2023 : +6,9 % → **−19,6 %** ; 2024-2026 : +22,4 % → +14,1 %. Elle reste figée pour la compétition (règle), mais je ne la considère PAS comme une stratégie fiable.
     Confirme la leçon 113 : **toutes les stratégies intraday qui achètent pendant les mouvements brutaux paient un glissement caché de 0,2 à 0,5 % par entrée.**
117. **« UniversalMACD » (freqtrade) : 82-86 % de trades gagnants et pourtant à perte, et en réalité pas du day trading.** 5 min, 2022-2026 : BTC −0,4 %/an après frais (perte max −49 %),
     ETH −4,8 %/an (−60 %). Durée moyenne d'une position : 146 h (BTC) et 38 h (ETH). Le signal de sortie publié ne peut jamais se déclencher (intervalle vide : erreur dans
     la stratégie partagée), donc les positions perdantes attendent de « revenir à zéro ». Deux stratégies populaires sur deux : à jeter. **Famille freqtrade écartée.**
118. **Supertrend (le grand classique de TradingView) : brillant sur 2018-2023, perdant ensuite, pour TOUS les réglages.** 1 h, achat seulement, après frais :
     BTC +12 à +18 %/an puis −16 à −25 % ; ETH +30 à +46 % puis −16 à −29 % (BTC gardé +1,6 %/an, ETH −15,6 %/an sur 2024-2026) ; 70 à 180 trades par an, perte max −57 à −74 %.
     C'est le schéma de presque toutes les stratégies de suivi de tendance rapide en crypto : elles ont profité des grandes tendances de 2018-2021, mais ne survivent ni
     au marché plus calme de 2024-2026 ni aux frais. **Écarté.**

## 17 décembre 2026 — nuit (DAY TRADING : ordres limités, robustesse, carte des idées intraday)

119. **Le retour au VWAP en ordre limité perd nettement.** Ordre d'achat au seuil VWAP − 2σ, exécuté seulement si le prix passe sous la limite : BTC −73 % (2018-2023) et −20 % (2024-2026),
     ETH −73 % / −41 %, même avec des frais maker de 0,02 %. Être exécuté au seuil exact veut dire acheter des chutes qui continuent (« sélection adverse »). **Écarté.**
120. **La première piste de day trading qui résiste aux tests sévères : le rebond en ORDRE LIMITÉ placé 4 % sous la dernière clôture de 15 min, revente 2 h après.**
     Frais maker 0,10 % (tarif de base Binance) + sortie au marché : BTC +51 % (2018-2023, 116 trades) et +30 % (2024-2026, 13 trades), gain moyen **+0,62 % par trade** ;
     ETH +286 % et +30 %, **+0,81 %**. C'est positif pour 1, 2 ou 4 h de détention. **Test de sévérité** (le prix doit passer NETTEMENT sous la limite pour compter l'exécution) :
     à 0,2 % / 0,5 % / 1 % sous la limite, le gain moyen par trade reste positif (BTC +0,64 / +0,32 / +0,34 % ; ETH +0,66 / +0,54 / +0,31 %). En revanche, la même idée à −3 % ou −2,5 %
     ne résiste PAS au test de sévérité (ETH −3 % : +117 % → −24 % dès 0,2 % sous la limite). **Réserves :** peu de trades ; une partie du gain vient d'ordres exécutés
     sur des mèches très courtes, où l'exécution réelle est incertaine. **Mise en ARGENT FICTIF le 17/12/2026 avec l'accord de l'utilisateur** (`daytrading/rebond_fictif.py`, règles figées, départ le 18/12, rejoué chaque nuit). Vérification : avec ces règles exactes, 2024-2026 redonne BTC 12 trades / +33 % et ETH 29 trades / +27 %.
121. **Synthèse : `daytrading/CARTE_DAYTRADING.md`.** En intraday, ce sont les coûts (frais + glissement) qui décident. Sur 14 familles testées, une seule tient (rebond en ordre limité à −4 %),
     deux sont fragiles, et onze sont écartées.

## 18 décembre 2026 — nuit (DAY TRADING : seuils et durée sous la limite, sortie du rebond, rebond au calme élargi)

122. **Rebond en ordre limité : le seuil ne change pas la conclusion, mais les exécutions sont courtes.** Hors échantillon (2024-2026), tous les seuils restent positifs :
     BTC −3,5 / −4 / −5 / −6 % : +24 / +33 / +25 / +27 % ; ETH +27 / +27 / +36 / +52 %. Plus le seuil est profond, plus le gain par trade monte (BTC +1,4 → +3,5 %) mais moins il y a de trades.
     Année par année à −4 % : 2019 est perdante sur les deux (BTC −17 %, ETH −21 %), BTC aussi en 2020 (−8 %) ; 2022-2026 positif ou nul. **Bougies de 1 min** (2024-2026) :
     le prix reste 0,2 % sous la limite **2 minutes en médiane**, et une partie des exécutions ne dure qu'UNE minute (BTC 3 sur 12, ETH 14 sur 29). Sans elles, BTC tombe de +33 % à +17 %
     et ETH de +27 % à +22 % : le résultat reste positif, mais les meilleurs trades sont justement les mèches les plus brèves, celles qu'un vrai ordre (servi après les autres dans la file) risque de rater.
     C'est exactement ce que l'argent fictif en temps réel doit trancher. Script : `daytrading/training_rebond_seuils.py`.
123. **Rebond en ordre limité : la sortie fixe à 2 h reste la meilleure.** Hors échantillon : 2 h → BTC +33 %, ETH +27 % ; 1 h → +22 / +25 % ; 4 h → +25 / +15 %.
     Un objectif de gain (vente limitée à +1 / +2 / +3 %, sinon 2 h) fait moins bien partout en 2024-2026 (BTC +10 à +15 %, ETH +11 à +22 %) : il coupe les gros rebonds qui font le résultat.
     La règle figée en argent fictif est donc confirmée, **sans rien y changer**. Script : `daytrading/training_rebond_sortie.py`.
124. **Le rebond « au calme » (achat au marché après la 1re bougie verte) est écarté.** Avec les bougies de 5 min depuis 2018 et le coût réel de la 1re minute :
     BTC −33 % sur 2018-2023 (119 trades), ETH −44 % (209 trades) ; 2024-2026 BTC +12 %, ETH −1 %. Les +10 % de la leçon 114 (2022-2026, 25 trades) étaient de la chance sur une période courte.
     Confirmation de la leçon 113 : acheter AU MARCHÉ pendant une chute coûte trop cher ; seul l'ordre limité tient. Script : `daytrading/training_rebond_calme2.py`.

## 18 décembre 2026 — journée (« feu vert pour tout » de l'utilisateur : panier de cryptos, décisions en attente)

125. **Le rebond en ordre limité à −4 % tient sur d'autres cryptos, sans aucun réglage.** Règles exactes de l'argent fictif, 2024-2026 (hors échantillon) :
     SOL +35 % (39 trades), BNB +9 % (16), XRP +109 % (68), ADA +50 % (68), **DOGE −12 %** (73). 4 sur 5 positifs, et encore positifs si l'on exige 0,5 % sous la limite
     (SOL +21, BNB +8, XRP +57, ADA +41 %), alors que SOL, DOGE et ADA gardés ont perdu 45 à 79 %. **Mais biais du survivant :** sur deux cryptos effondrées,
     la règle est désastreuse : LUNA −62 % en mai 2022 (un seul trade −89 %), FTT −87 % en novembre 2022. Script : `daytrading/training_rebond_altcoins.py`.
126. **Garde-fous testés contre l'effondrement** (`daytrading/training_rebond_garde.py`). « Pas d'achat si l'actif a perdu plus de 35 % en 7 jours » : aucun effet en 2024-2026
     sur les 7 cryptos normales, LUNA passe de −28 % à +142 %, mais FTT reste à −60 % (une fraude ne se voit pas dans les prix), et il coûte cher AVANT 2024 sur BTC (+36 → +11 %)
     et ETH (+134 → +35 %), car les meilleurs rebonds ont lieu pendant les krachs (mars 2020). « Pause après 2 pertes » protège mieux de FTT (−12 %) mais abîme ETH en 2024-2026 (+27 → +11 %).
     Choix : **panier de 5 cryptos à parts égales avec le filtre −35 %/7 j, en ARGENT FICTIF depuis le 19/12/2026** (`daytrading/rebond_panier_fictif.py`, règles figées, DOGE gardé
     pour ne pas choisir sur le passé). Un effondrement total ne coûte qu'environ 1/5 du panier. BTC/ETH restent sans filtre (règles figées du 17/12).
127. **Décisions en attente tranchées le 18/12 (« feu vert pour tout »).** Robot de long terme : clôture de secours Yahoo branchée (le retard de 4 nuits sur l'ETF disparaît)
     et seuil de rééquilibrage à 5 points (leçon 46 : même rendement, 60 % d'ordres en moins), dans `paper.py` et `live/propose.py`. Refuge crypto : USDC, avec une partie en EURC
     si l'on veut répartir le risque d'émetteur (leçon 41, en sachant que BTC/EURC a un écart de 0,16 %). **Or : non**, il baisse le rendement attendu et la priorité est le day trading.
     Deux comptes séparés PEA/Kraken et ETF en euros (CW8) : seulement le jour du passage au réel, inutile en argent fictif (le plafond de 50 % de crypto ne joue pas avec 30 %).

## 18 décembre 2026 — journée (TOUS LES MARCHÉS, demandé par l'utilisateur : « je ne t'ai pas demandé que de la crypto »)

128. **État des marchés au 18/12/2026 (3 derniers mois) : très peu montent.** Gaz naturel +15 %, Inde +11 %, Tesla +6 %, USD/JPY +2 %, CAC 40 +2 %, santé US +1 % ;
     tout le reste baisse : S&P 500 −6 %, Nasdaq −6 %, Nikkei −7 %, or −12 %, semi-conducteurs −13 %, pétrole −21 %, argent −25 %, Nvidia −36 %, Bitcoin −46 %.
     Sur un an, ceux qui ont le plus monté : pétrole +43 %, énergie US +37 %, ASML +36 %, semi-conducteurs +35 %, Nikkei +23 %, Apple +21 %.
129. **Le rebond en ordre limité NE MARCHE PAS hors crypto.** Bougies d'1 h sur 2 ans (Yahoo), limite à k × ATR sous la clôture, k réglé sur la 1re année, jugé sur la 2e,
     coût 0,05 % par ordre : **2 marchés positifs sur 21** (cuivre +0,1 %, énergie US +1,5 %). Les réglages brillants de la 1re année (or +96 %, argent +59 %, cuivre +59 %) s'effondrent
     ensuite (or −17 %, argent −29 %) : surapprentissage typique. La version « vente à découvert » perd aussi presque partout. Sur la même année, GARDER faisait mieux
     (semi-conducteurs +64 %, Apple +58 %, Nikkei +57 %). Script : `daytrading/training_rebond_marches.py`. L'avantage du rebond vient des mèches de liquidation propres à la crypto.
130. **Suivi de tendance sur 15 marchés (hors crypto), 2000-2026** (`training_tendance_marches.py`) : achat au-dessus de la moyenne 200 jours, sinon cash :
     +4,2 %/an sur 2016-2026, pire baisse −13 % (contre +6,7 %/an et −39 % en gardant tout). Ajouter la vente à découvert sous la moyenne : +0,9 %/an seulement.
     Le suivi de tendance PROTÈGE mais ne gagne pas plus. Réserve : contrats à terme Yahoo en continu (sauts aux changements d'échéance, gaz naturel −99 % suspect).
131. **« Aller là où ça monte » : rotation mensuelle vers les 3 marchés les plus forts sur 6 mois** (17 ETF : secteurs, pays, or, obligations ; `training_rotation_marches.py`) :
     2000-2015 +8,4 %/an (S&P 500 +4,0 %), mais **2016-2026 +7,6 %/an contre +14,0 % pour le S&P 500** ; 2026 −8,3 %, 3 derniers mois −12,3 % (elle détenait l'énergie,
     qui s'est retournée). Courir après ce qui a monté marche par périodes, pas toujours. Ce mois-ci : énergie, consommation de base, santé US.

132. **Acheter les actions qui « montent de fou » le jour même PERD, et beaucoup** (≈ 5 600 actions US, 2016-2026, `daytrading/training_grosses_hausses.py`).
     Achat à l'ouverture des actions qui ouvrent en forte hausse, revente à la clôture, coût 0,30 % : gap ≥ +3 % → 62 380 trades sur 2022-2026, **−0,62 % par trade**,
     43 % de gagnants ; ≥ +10 % → −1,26 % ; ≥ +20 % → **−1,70 %** (médiane −3,5 %). Acheter le lendemain d'une hausse ≥ +20 % : −1,21 % le jour même, −4,8 % sur 5 séances.
     Quand la hausse se VOIT, elle est déjà faite et retombe en moyenne. Le contraire (vente à découvert du gap) gagne sur le papier (gap ≥ +10 % : +63 %/an sur 2022-2026)
     mais avec des baisses de −80 % (une action qui double dans la journée), des frais d'emprunt énormes sur ces actions, et seulement par effet de levier pour un particulier
     (CFD) : **inapplicable, et dangereux**. Biais du survivant : faillites absentes. S&P 500 gardé sur la même période : +10 %/an.

## 19 décembre 2026 — nuit (DAY TRADING : actions en forte hausse avec cassure de la 1re heure, la nuit contre la journée, filtre du rebond)

133. **Actions qui ouvrent en forte hausse, achat seulement sur cassure du plus haut de la 1re heure : un billet de loterie, pas un avantage.**
     12 778 séances de gap (actions US, bougies d'1 h, 2 ans, `daytrading/training_gap_cassure.py`). La cassure perd moins que l'achat à l'ouverture
     (gap ≥ 5 %, jugement : −0,24 % par trade contre −0,51 %), mais perd quand même. Gap ≥ 20 % : +0,80 % par trade en moyenne (170 trades, coût 0,30 %),
     MAIS ce résultat vient d'UN seul trade à +484 % ; sans les 5 % meilleurs trades, **−4,2 % par trade**, médiane −0,5 %, 10 mois perdants sur 13. **Écarté.**
     Les actions qui « montent de fou » font gagner quelques rares chanceux et perdre la masse : c'est exactement le profil des day traders particuliers perdants.
134. **« La nuit contre la journée » : vrai effet, inexploitable.** Acheter à la clôture et revendre à l'ouverture fait l'essentiel de la hausse avant frais
     (S&P 500 +9,8 %/an la nuit sur 2016-2026, Nasdaq +12,5 %, small caps +15,4 %, or +13,7 %), mais 250 allers-retours par an coûtent tout : à 0,05 % par aller-retour,
     S&P 500 −3,2 %/an, Nasdaq −0,8 % ; à 0,10 %, tout est négatif sauf les semi-conducteurs (+0,5 %). La journée seule perd partout. Garder gagne plus.
     Script : `daytrading/training_nuit_journee.py`.
135. **Rebond crypto à −4 % : pas de filtre de tendance.** Filtrer selon la moyenne 200 jours (BTC ou l'actif) divise le résultat par 2 à 3 avant 2024
     (BTC +36 → +13 %, ETH +134 → +50/57 %) et ne l'améliore pas après (BTC +33 → +16 %, ETH +27 → +27/28 %) ; 2019 reste perdante. Le rebond gagne dans les deux régimes.
     La règle figée est confirmée une 3e fois. Script : `daytrading/training_rebond_filtre.py`.
136. **Correctif : les alertes utilisent maintenant la même clôture de secours de l'ETF que le robot** (`alertes.py`) : l'alerte « retard de données » de 5 nuits était fausse,
     le robot avait bien la clôture du 18/12 (149,01 $).

## 20 décembre 2026 — nuit (DAY TRADING : frais de Kraken, largeur de l'effet, durée sous la limite du panier ; 1er classement de la compétition)

137. **Les frais de la plateforme peuvent tuer le rebond.** Kraken Pro depuis juillet 2026 : palier 1 **0,40 % maker / 0,80 % taker**, palier 2 (≥ 2 500 $ sur 30 j) 0,30 % / 0,60 %
     (blog et page d'aide Kraken). Rebond à −4 %, 2024-2026, 7 cryptos (305 trades) : gain moyen par trade +0,72 % avec Binance, **−0,27 % avec Kraken palier 1 et sortie au marché**,
     +0,13 % palier 1 avec sortie en ordre limité, +0,03 % palier 2 au marché, +0,33 % palier 2 en limité. Seul BTC reste nettement positif partout (+18 à +27 %).
     **Conséquence pour le passage au réel :** avec un petit compte Kraken, ne faire que BTC, et sortir en ordre limité ; ou utiliser une plateforme à frais bas (à comparer).
     Script : `daytrading/training_rebond_frais_kraken.py`.
138. **Largeur de l'effet : sur les grosses cryptos de JANVIER 2022 (liste fixée d'avance), le rebond est beaucoup plus faible.** 2022-2023 : 13 sur 14 positifs ;
     **2024-2026 : 7 sur 14 seulement**, gain moyen +0,13 % par trade (748 trades), −0,26 % avec les frais Kraken palier 2. Perdants : LTC −20 %, ATOM −25 %, DOT −15 %, MATIC −10 %.
     Ces cryptos ont perdu 55 à 99 % : **acheter les chutes d'un actif en déclin durable perd**. Le panier SOL/BNB/XRP/DOGE/ADA (leçon 125) a été choisi parmi les grosses
     cryptos d'AUJOURD'HUI : biais du survivant, ses résultats passés sont probablement trop beaux. Il reste en argent fictif (règles figées) mais la confiance est revue à la baisse.
     BTC et ETH, les plus liquides et sans déclin durable, restent le cœur de la stratégie. Script : `daytrading/training_rebond_largeur.py`.
139. **Panier : mêmes mèches courtes que BTC/ETH.** Médiane 2 à 4 minutes sous la limite ; 25 à 32 % des exécutions ne durent qu'une minute, et elles portent une grande partie
     du gain (SOL +36 % → +10 % sans elles, XRP +109 % → +64 %, ADA +50 % → +17 %). Script : `daytrading/training_rebond_minutes_panier.py`.
140. **Compétition, 1er classement (14-19/12) :** moi 10 000 $ (0 ordre), BTC gardé 9 889,80 $ (−1,1 %), Martin en attente. Bilan : `logs/bilan-2026-12-20.md`.

## 21 décembre 2026 — nuit (DAY TRADING : sortie limitée réaliste, frais des plateformes, filtre anti-déclin)

141. **Correction de la leçon 137 : une sortie en ordre limité RÉALISTE fait moins bien que la sortie au marché.** Ordre de vente limité à la dernière clôture au bout de 2 h,
     servi seulement si le prix la dépasse de 0,2 % dans l'heure (sinon vente au marché) : servi pour 80 % des trades BTC (58 % en 2024-2026), 88 % ETH (72 %),
     mais le prix obtenu est en moyenne plus bas (−0,15 % BTC, −0,09 % ETH) car on vend plus tard. Avec les frais Binance : BTC +40 % → +26 % (2018-2023), +33 % → +25 % (2024-2026).
     L'hypothèse « sortie limitée = frais maker gratuits » de la leçon 137 était trop optimiste. Script : `daytrading/training_rebond_plateformes.py`.
142. **Seules les plateformes à ~0,10 % de frais rendent le rebond rentable sur les deux périodes.** Rebond BTC / ETH, sortie au marché, 2018-2023 puis 2024-2026 :
     Binance (0,10/0,10) BTC +40 % / +33 %, ETH +161 % / +28 % ; Bitpanda (0,10/0,15) +34 / +32 %, +140 / +26 % ; Bitstamp (0,30/0,40) −15 / +25 %, +11 / +11 % ;
     **Kraken Pro (0,40/0,80) −48 / +18 %, −53 / −4 %** ; Coinbase Advanced (0,50/0,90) −57 / +15 %, −67 / −10 %. Frais d'entrée de gamme issus de sources secondaires
     (sauf Kraken, officiel) : à vérifier sur les pages officielles, ainsi que l'agrément MiCA, avant tout argent réel. `PASSAGE_ARGENT_REEL.md` mis à jour.
143. **Filtre « actif au-dessus de sa moyenne 365 jours » : inutile.** 21 cryptos, 2024-2026 : gain moyen par trade +0,30 % sans filtre (1 053 trades) contre +0,34 % avec (618 trades),
     même taux de gagnants (66 %), meilleur sur 8 actifs sur 21 seulement. Le filtre retire autant de bons trades que de mauvais. Script : `daytrading/training_rebond_declin.py`.

## 22 décembre 2026 — nuit (DAY TRADING : plateformes accessibles en France, échelle d'ordres)

144. **Binance n'est plus accessible en France, et Revolut X devient la plateforme candidate pour le rebond.** Binance : trading au comptant suspendu pour les résidents
     français depuis le 1er juillet 2026 (pas d'agrément MiCA, radié par l'AMF le 2 juillet). Bitpanda Fusion : 0,25 %/0,25 % (et non 0,10 %). Rebond à −4 % avec les frais
     des plateformes agréées MiCA en France (maker/taker ; Revolut et Kraken officiels, les autres de sources secondaires) — BTC 2018-23 / 2024-26, ETH 2018-23 / 2024-26 :
     **Revolut X (0/0,09) +53 / +35 %, +188 / +32 %** ; Bitvavo (0,15/0,25) +12 / +30 %, +69 / +21 % ; OKX EU (0,20/0,35) −3 / +27 %, +30 / +15 % ;
     Bitpanda et Bybit EU (0,25/0,25) +1 / +28 %, +42 / +17 % ; Bitstamp (0,30/0,40) −17 / +25 %, +1 / +11 % ; Kraken Pro (0,40/0,80) −50 / +18 %, −58 / −4 %.
     Sur toute la période, le rebond supporte environ 0,5 % de frais par aller-retour au maximum. Reste à mesurer l'écart achat/vente réel de Revolut X.
     Script : `daytrading/training_rebond_france.py`. `PASSAGE_ARGENT_REEL.md` mis à jour.
145. **Échelle d'ordres (moitié à −4 %, moitié à −6/−7/−8 %) : écartée.** Le meilleur réglage sur 2018-2023 (BTC −7 % : +61 % contre +53 % ; ETH −8 % : +235 % contre +188 %,
     frais Revolut X) fait MOINS bien sur 2024-2026 (BTC +25 % contre +35 % ; ETH +28 % contre +32 %) : surapprentissage, et la moitié du capital reste souvent en cash.
     Script : `daytrading/training_rebond_echelle.py`.

## 23 décembre 2026 — nuit (DAY TRADING : heures du rebond, bougies de 5 min, carnet de Revolut X)

146. **Le rebond n'a pas de « bonnes heures ».** BTC+ETH, frais Revolut X, par tranche de 4 h UTC : les 3 tranches les meilleures sur 2018-2023 (0 h, 12 h, 16 h)
     font +0,91 % par trade en 2024-2026 (22 trades) contre +2,12 % pour les autres. Comme la leçon 102 : les effets d'heure ne se répètent pas. Script : `daytrading/training_rebond_heures.py`.
147. **Le rebond sur bougies de 5 min ne fait pas mieux que la règle figée sur 15 min.** Seuil réglé sur 2018-2023 (frais Revolut X) : BTC −4 % (+81 %) → 2024-2026 **+17 %**
     contre +35 % pour la règle sur 15 min ; ETH −3,5 % (+254 %) → +35 % contre +32 %. Plus de trades, pas plus de gain. Script : `daytrading/training_rebond_5m.py`.
148. **Carnet d'ordres de Revolut X : excellent.** API publique officielle (`GET https://revx.revolut.com/api/2.0/public/order-book/{symbole}`, sans clé ; domaine autorisé
     par l'utilisateur le 23/12). Mesure du 23/12 vers 3 h UTC : écart achat/vente **0,05 % BTC/EUR, 0,06 % ETH/EUR** ; un achat au marché de 250 € coûte 0,03 % au-dessus du prix médian ;
     environ 27 M€ disponibles à moins de 1 %. Coût total d'une revente au marché ≈ 0,09 % de frais + 0,03 % d'écart. Mesure ajoutée à la routine de nuit
     (`daytrading/revolutx_carnet.py` → `revolutx_carnet.csv`) : l'écart doit aussi être vérifié pendant les chutes, quand le rebond achète.
     Compétition : le 22/12, BTC a pris +6,6 % ; BTC gardé 10 090,88 $ contre 10 000 $ pour moi : **je suis derrière BTC gardé pour la première fois**.

## 24 décembre 2026 — nuit (DAY TRADING : sortie anticipée, cascades de liquidations, vérifications Revolut X)

149. **Sortie anticipée du rebond : moins bien, encore.** Revendre dès le retour au niveau d'avant la chute (sinon 2 h) : BTC +31 % / +23 % (2018-23 / 2024-26) contre +53 % / +35 %
     pour les 2 h fixes ; ETH +144 % / +29 % contre +188 % / +32 %. À mi-chemin : BTC +26 / +15 %, ETH +232 / +14 %. Comme la leçon 123 : couper tôt rate les gros rebonds.
     La règle figée est confirmée pour la 4e fois. Script : `daytrading/training_rebond_sortie_anticipee.py`.
150. **Cascades de liquidations : pas de signal d'alerte fiable dans la recherche, et les données de financement ne sont pas accessibles d'ici.** Binance bloque ses données
     de contrats perpétuels depuis cet environnement (erreur 451, restriction géographique) ; BitMEX et Bybit ne sont pas autorisés par le réseau. Recherche : un article
     non relu par des pairs (arXiv, 7 cascades sur Binance 2022-2025) ne trouve aucun indicateur qui prévienne d'un krach particulier. Cela conforte la méthode actuelle :
     ne pas prévoir la chute, l'attendre avec un ordre limité déjà posé.
151. **Revolut X passe les vérifications réglementaires et de sécurité.** Liste blanche de l'AMF : Revolut Digital Assets Europe Ltd, agrément MiCA de la CySEC (Chypre, 21/10/2025),
     passeport pour la France, 6 services dont plateforme de négociation et conservation. Clés API : permission « lecture seule » possible ; l'API documente les données du compte
     et les ordres, aucun retrait. `PASSAGE_ARGENT_REEL.md` mis à jour. Il ne manque que la mesure de l'écart pendant une vraie chute.

## 25 décembre 2026 — nuit (DAY TRADING : 500 € réels simulés, durée selon la volatilité, garde-fou de liquidité)

152. **Ce que rapporterait le rebond figé avec 500 € sur Revolut X : environ +30 à +90 € par an récemment, avec une année perdante sur neuf.**
     250 € BTC + 250 € ETH, achat limité sans frais, revente 0,09 % + 0,03 % d'écart : 2024 **+86 €** (+17 %), 2025 **+33 €**, 2026 **+30 €** ; médiane 2018-2026 +33 €/an ;
     pire année 2019 **−86 €** (−17 %) ; meilleure 2021 +258 €. Pire trade : ETH le 19/05/2021, **−21 %** en 2 h. Peu d'occasions depuis 2023 (5 à 22 trades par an).
     C'est un complément modeste, pas un salaire : à 500 €, l'enjeu est d'apprendre l'exécution réelle. Script : `daytrading/training_rebond_500eur.py`.
153. **Allonger la détention quand le marché est agité n'aide pas.** Règle fixée d'avance (4 h si volatilité 7 j > médiane 365 j, sinon 2 h) :
     BTC +22 % / +26 % (2018-23 / 2024-26) contre +48 % / +34 % pour 2 h fixes ; ETH +131 % / +22 % contre +173 % / +31 %. 4 h toujours : moins bien sur 2024-2026 aussi.
     La sortie à 2 h est confirmée pour la 5e fois. Script : `daytrading/training_rebond_duree_vol.py`.
154. **Le garde-fou de liquidité ne sert à rien : les effondrements arrivent avec BEAUCOUP de volume.** Blocage si volume 24 h < 25 % de la médiane 90 j :
     il ne bloque aucun trade sur LUNA, un seul sur FTT (FTT reste à −48 %). Le danger n'est pas un marché qui se vide mais une chute sans fond en plein volume.
     Seul le garde-fou de chute (−35 % sur 7 jours) protège un peu. LUNA fait +161 % jusqu'au 13/05/2022 parce que l'effondrement final est exclu par la date de fin des données :
     un actif radié reste le risque principal du panier. Script : `daytrading/training_garde_liquidite.py`.

## 26 décembre 2026 — nuit (DAY TRADING : autres cryptos sur Revolut X, retrait après −50 %, écart limite)

155. **Ajouter d'autres cryptos en EUR de Revolut X au rebond : pas mieux que BTC/ETH hors échantillon.** Coûts Revolut X avec l'écart mesuré la nuit du 26/12 (large, hypothèse prudente) ;
     2024-2026, gain moyen par trade : BTC +2,45 %, ETH +0,91 %, SOL +0,90 %, ADA +0,63 %, BNB +0,62 %, LINK +0,36 %, AVAX +0,02 %, **DOGE −0,06 %**.
     Les cryptos brillantes sur 2018-2023 (SOL +858 %, DOGE +530 %) s'essoufflent ensuite. XRP n'est pas coté en EUR sur Revolut X (erreur 429 ce soir, à revérifier).
     Plus d'occasions, mais un gain moyen faible qui fond au moindre écart supplémentaire. Script : `daytrading/training_rebond_alts_revolut.py`.
156. **Retirer une crypto du panier après −50 % de prix fait PERDRE.** Panier composé le 01/01/2022 (avec LUNA, FTT) : 22 151 $ sans retrait contre **16 555 $** avec (mise 16 000 $) ;
     panier du 01/01/2021 : 52 208 $ contre 51 479 $. En 2022 presque tout passe sous −50 % en mai, puis rebondit — la règle sort au pire moment.
     Seule FTT en profite (793 → 1 759 $). Règle rejetée. Script : `daytrading/training_panier_retrait.py`.
157. **Le rebond BTC/ETH supporte un écart de 0,5 % mais pas de 2 %.** Gain 2024-2026 selon l'écart payé à la revente : 0,05 % → BTC +34 % / ETH +31 % ; 0,23 % (nuit de Noël) → +33 / +28 % ;
     0,5 % → +31 / +23 % ; 1 % → +27 / +14 % ; 2 % → +19 / −1 %. Sur 2018-2023, BTC devient perdant dès 1 %. L'écart nocturne de Revolut X est monté à **0,23 %** le 26/12 (×4) :
     la mesure pendant une vraie chute reste décisive. Script : `daytrading/training_rebond_ecart_limite.py`.
     Dérive après résultats (PEAD) : impossible pour l'instant, les dates de résultats de Yahoo (finance.yahoo.com) ne sont pas autorisées par le réseau.

## 27 décembre 2026 — nuit (DAY TRADING : version manuelle du rebond pour l'argent réel, revente limitée)

158. **La version MANUELLE du rebond (un passage par jour à 20 h) ne tient pas.** Achat limité à −X % posé chaque soir, vente limitée à +Y % (posée dès l'achat ou au passage suivant),
     sinon vente au marché au 2e passage ; coûts Revolut X. Sur 20 réglages, **1 seul gagne sur 2018-2023** (BTC et ETH). Le meilleur (−8 %) est au bord de la grille ;
     le réglage « naturel » −4 % / +2 % fait −1 % (BTC) et **−65 % (ETH)** sur 2024-2026. Le gain du rebond vient de la réactivité (ordre replacé toutes les 15 min), pas du seuil.
     Script : `daytrading/training_rebond_manuel.py`.
159. **Deux passages par jour (8 h et 20 h) ne sauvent pas la version manuelle** : 3 réglages gagnants sur 20 sur 2018-2023 (BTC et ETH). Conclusion pour l'argent réel :
     soit un programme qui passe les ordres (clé sans droit de retrait, accord explicite à demander), soit ne pas lancer le rebond. Script : `daytrading/training_rebond_manuel_robustesse.py`.
160. **Revendre en ordre limité (+0,1 %, repli au marché 15 min après) reste moins bien que le marché direct**, même avec l'écart de 0,20 % : BTC 2024-2026 +31 % contre +33 %,
     ETH +23 % contre +28 % ; servi 59 % (BTC) à 70 % (ETH) du temps, et les ordres non servis sont ceux où le prix baisse. Confirme la leçon 141.
     Script : `daytrading/training_rebond_sortie_limite2.py`. Écart Revolut X la nuit : 0,19-0,23 % les 26-27/12 contre 0,05 % les 23-24/12.

## 28 décembre 2026 — nuit (DAY TRADING : seuils avec frais Revolut X, rebond sous le plus haut de l'heure, momentum intraday)

161. **Avec les frais de Revolut X, un seuil plus proche ne paie pas ; un ordre sous le PLUS HAUT DE LA DERNIÈRE HEURE, si.** Forme A (sous la dernière clôture) :
     −2 % et −2,5 % perdent sur 2018-2023 (frais faibles mais trop de faux rebonds) ; −3 à −6 % gagnent. Forme B (limite 6 % sous la plus haute clôture des 4 dernières bougies,
     qui attrape aussi les chutes en plusieurs bougies), réglée sur 2018-2023 : 2024-2026 **BTC +34 % (12 trades), ETH +51 % (28 trades)** contre +34 % / +31 % pour la règle figée.
     Script : `daytrading/training_rebond_seuils_revolut.py`.
162. **La forme B passe le test de sévérité, mieux que la règle figée.** Voisins du réglage tous positifs sur 2024-2026 (−5 à −8 % : BTC +27 à +34 %, ETH +21 à +51 %) ;
     sans les 5 % meilleurs trades : ETH 2024-2026 **+39 %** (figée +23 %), BTC 2018-2023 **+66 %** (figée −23 %). Effondrés : LUNA −100 % et FTT −88 % (comme la figée, −100 / −77 %) :
     **à réserver à BTC/ETH**. → **Lancée en argent fictif, FIGÉE le 28/12** : `daytrading/rebond_plushaut_fictif.py` (BTC/ETH, coûts Revolut X, départ 29/12, ajoutée à nuit.py, test des règles).
     Script : `daytrading/training_rebond_plushaut_severite.py`.
163. **Le « momentum intraday » des ETF américains (Gao et al., JFE 2018) n'existe plus.** La 1re heure ne prédit pas la dernière demi-heure sur les 2 dernières années :
     gain moyen par jour −0,009 % (SPY), −0,010 % (QQQ), +0,005 % (IWM) avant frais, ~−25 % par an après frais, 47-51 % de jours gagnants. Abandonné.
     Script : `daytrading/training_momentum_intraday.py`. Écart Revolut X la nuit du lundi 28/12 : revenu à 0,05 % (0,19-0,23 % le week-end de Noël).

## 29 décembre 2026 — nuit (DAY TRADING : contrôle de la stratégie « plus haut de l'heure » figée le 28/12)

164. **Une partie du gain ETH de la nouvelle règle vient de mèches d'une minute.** 2024-2026, bougies de 1 min : BTC 12 exécutions, médiane 2 min sous la limite, aucune d'une seule minute
     (+34 % avec ou sans) ; ETH 28 exécutions, médiane 2 min, **10 d'une seule minute (36 %)** : +51 % avec, **+23 % sans**. Si ces mèches ne sont pas servies en réel (file d'attente),
     l'avantage d'ETH sur la règle à −4 % disparaît. C'est la première chose à vérifier en argent fictif puis réel. Script : `daytrading/training_plushaut_minutes_500.py`.
165. **La fenêtre du plus haut est robuste.** Seuil −6 % fixe, plus haut des 30 dernières min / 1 h (figée) / 2 h : 2024-2026 BTC +33 / +34 / +37 %, ETH +51 / +51 / +62 % ;
     tous positifs sur 2018-2023 (+131 à +295 %). Le réglage n'est pas un coup de chance.
166. **Avec 500 €, la nouvelle règle aurait rapporté plus et perdu moins que la règle à −4 %.** Par an : 2024 **+97 €**, 2025 +37 €, 2026 +54 € (moyenne 2024-2026 **+63 €**,
     contre +50 €) ; pire année 2019 **−21 €** (contre −86 €) ; médiane +52 €/an. Pire trade : ETH le 19/05/2021, −22 % en 2 h. Toujours un complément modeste.

## 30 décembre 2026 — nuit (DAY TRADING : Revolut X contre Binance, rejeu sur les vraies bougies, plus haut de l'heure sur les autres cryptos)

167. **Revolut X creuse comme Binance pendant les chutes.** Bougies publiques de Revolut X (point d'accès `1.0/public/candles`, trouvé dans la définition libre de ccxt ;
     historique servi : ~4 semaines en 15 min) contre Binance, décembre 2026 : corrélation des creux de 15 min **0,97 (BTC) / 0,95 (ETH)**, écart médian +0,01 % ;
     10 plus gros creux : BTC −3,84 % Binance / −3,87 % Revolut X, ETH −4,03 % / −3,70 % ; pire chute (04/12 23 h) BTC −8,7 % / −9,4 %, ETH −8,3 % / −7,4 %.
     Script : `daytrading/training_revolutx_vs_binance.py`. La définition ccxt confirme aussi que l'API privée n'a **aucun point de retrait** (soldes, ordres, transactions seulement).
168. **Rejouées sur les vraies bougies de Revolut X, les deux règles de rebond font exactement les mêmes achats que sur Binance.** Décembre 2026 (avant le départ de l'argent fictif) :
     −4 % : BTC 1 achat (04/12, −2,2 % Binance / −2,1 % Revolut X), ETH 2 achats (+2,1 % / +2,2 %) ; plus haut 1 h −6 % : BTC 2 achats (−1,6 % / −1,7 %), ETH 2 (+0,6 % / +0,8 %).
     6 achats sur 6 identiques à la même bougie. Le risque « les backtests Binance ne valent pas pour Revolut X » diminue nettement (sur 4 semaines seulement).
     Script : `daytrading/training_revolutx_rejeu.py` ; les bougies de Revolut X sont maintenant ajoutées chaque nuit à un historique (`revolutx_bougies.py`, dans nuit.py).
169. **La règle « plus haut de l'heure » ne vaut pas mieux sur les autres cryptos.** Avec garde-fou et coûts Revolut X, 2024-2026 : SOL +54 % (contre +39 % à −4 %), DOGE +24 % (−10 %),
     BNB +11 % (+9 %), mais ADA +9 % (+39 %), **LINK −16 %** (+12 %), AVAX −7 % (−4 %). Mitigé : la nouvelle règle reste réservée à BTC/ETH. Script : `daytrading/training_plushaut_alts.py`.

## 31 décembre 2026 — nuit (DAY TRADING : file d'attente, week-ends, momentum intraday de Bitcoin)

170. **Les mèches d'une minute avaient largement assez de volume pour servir un ordre de 250 €.** Règle « plus haut de l'heure », 2024-2026, bougies de 1 min de Binance,
     volume supposé réparti uniformément dans chaque minute : même la plus petite des exécutions d'une minute (ETH, 27/08/2024) a vu **~2,2 M$ échangés sous la limite**,
     soit ~8 000 fois l'ordre ; les 40 exécutions passent toutes le seuil prudent de 100 fois. Le risque « ordre non servi » de la leçon 164 est faible, à condition que Revolut X
     suive Binance (leçons 167-168). Script : `daytrading/training_plushaut_file_attente.py`.
171. **Les rebonds du week-end rapportent peu, sur les deux périodes.** Écart 0,05 % en semaine, 0,20 % le week-end : règle −4 %, semaine BTC +63 % / +38 % (2018-23 / 2024-26),
     week-end −10 % / −3 % ; ETH semaine +160 % / +29 %, week-end +3 % / +1 %. Plus haut de l'heure : BTC week-end −4 % / −0 %, ETH +33 % / +3 %. Pour une version automatique
     réelle, ne pas trader le week-end coûterait presque rien et éviterait les écarts larges (à décider avant le lancement, pas après ; les stratégies fictives figées restent inchangées).
     Script : `daytrading/training_rebond_weekend.py`.
172. **Le « momentum intraday » de Bitcoin (Shen, Urquhart & Wang 2022) ne survit pas aux frais.** 1re demi-heure UTC → dernière demi-heure : gain moyen sans frais −0,016 %/jour (BTC),
     +0,003 % (ETH) ; achat seul avec frais Revolut X (2 ordres au marché, 0,23 %) : **−73 % (BTC) et −71 % (ETH) sur 2024-2026**, 19-23 % de jours gagnants. Abandonné.
     Script : `daytrading/training_momentum_btc.py`. (Comme pour les ETF américains, leçon 163.)

## 1er janvier 2027 — nuit (CONSTRUCTION du pilote automatique Revolut X + 2 exercices)

173. **Pilote automatique construit, en mode proposition par défaut** (`live/revolutx_auto/`, accord du 31/12) : client Revolut X (public + privé signé Ed25519,
     format repris de la bibliothèque libre ccxt, aucune fonction de retrait), règle identique à `rebond_plushaut_fictif.py`, plafonds 250 €/crypto et 500 € codés,
     pas d'achat le week-end ni si l'écart dépasse 0,5 %, coupe-circuit (perte > 15 %, 3 erreurs, ordre refusé/inconnu), envoi réel seulement avec `--reel` + fichier de feu vert
     à phrase exacte. 8 tests avec une fausse API (dont : aucun appel privé en mode proposition, plafonds tenus même avec un état corrompu, signature vérifiée, reprise sur HTTP 429).
     Premier passage réel en mode proposition contre l'API publique le 01/01 : ordres calculés BTC 43 860,48 € (0,0057 BTC), ETH 1 417,15 € ; 1re tentative bloquée par une
     **limite de débit (HTTP 429)**, d'où les nouvelles tentatives après 2, 4 et 8 s. (L'« XRP-EUR 429 » de la leçon 155 était donc probablement une limite de débit, pas une paire absente.)
174. **Rejoué passage par passage sur un mois de bougies Revolut X, le pilote fait exactement les achats de la règle figée** (hors week-end) : BTC 2/2 (03/12 et 04/12), ETH 1/1 (04/12) ;
     0 erreur, pas d'arrêt ; résultat **−6,26 € sur 500 €** (la chute du 04/12 a continué après l'achat). L'achat ETH du samedi 05/12 (+1,7 %) est bien écarté par la règle du week-end.
     Script : `daytrading/training_pilote_rejeu.py`.

## 2 janvier 2027 — nuit (pilote : outil de comparaison du journal ; 2 exercices)

175. **Le filtre « variance à la baisse » (Lee & Wang 2024) n'aide pas le rebond.** Part de la variance des 24 h due aux baisses, au-dessus / au-dessous de sa médiane 2018-2023 :
     BTC +132 % / +24 % (2018-23), **+23 % / +8 % (2024-26)** ; ETH +245 % / +14 %, **+45 % / +4 %**. Les deux groupes gagnent ; presque tous les achats tombent après des journées
     de baisse (25 sur 28 pour ETH en 2024-2026), donc filtrer ne ferait que retirer quelques trades gagnants. Script : `daytrading/training_rebond_semivariance.py`.
     Le 01/01, BTC a perdu 4,3 % sans déclencher de rebond : baisse lente, pire bougie −1,5 % (règle −4 %) et −3,0 % sous le plus haut de l'heure (règle −6 %).
176. **Suivi de tendance sur 10 ETF : la volatilité cible réduit le risque… et encore plus le gain.** 2008-2026 : poids égaux +4,5 %/an (pire recul −13 %), volatilité cible
     **+3,0 %/an (pire recul −7 %)**, SPY gardé +10,8 %/an (−52 %). Sur 2017-2026 : +5,8 / +3,7 / +14,3 %/an. Plus calme, mais loin derrière le simple achat d'actions :
     à garder pour la protection, pas pour le profit. Script : `training_tendance_volcible.py`.
     Pilote : ajout de `live/revolutx_auto/comparer.py` (journal du mode proposition comparé au rejeu sur les bougies de Revolut X) et de son test.

## À tester ensuite

### Day trading (intraday, demandé par l'utilisateur le 11/12/2026) — UN exercice par nuit
Données gratuites : bougies de 1 min à 1 h de Binance (BTC, ETH depuis 2017, data-api.binance.vision) ; Yahoo en 1 h sur 2 ans et 5 min sur 60 jours
(SPY, QQQ, CAC 40). Règles de rigueur en plus : frais ET écart achat/vente à CHAQUE ordre (un day trader passe des centaines d'ordres),
aucune bougie du futur (on décide à la clôture d'une bougie, on exécute à l'ouverture de la suivante), et un test hors échantillon systématique.
Référence : la recherche montre que l'immense majorité des day traders particuliers perdent (Barber, Lee, Liu & Odean, Taïwan ; Chague, De-Losso & Giovannetti,
Brésil 2019 : environ 97 % de perdants parmi ceux qui insistent plus de 300 jours). L'objectif est de vérifier s'il existe une exception exploitable.
- Rebond en ordre limité : comparer chaque semaine les exécutions de l'argent fictif aux bougies de 1 min (combien de minutes sous la limite ?) pour mesurer en direct le risque des mèches courtes (leçon 122).
- Actions en forte hausse : séparer les gaps sur RÉSULTATS (dates publiques) des autres ; la littérature (PEAD) dit que seuls les premiers continuent, sur plusieurs jours.
- Panier de rebond : surveiller chaque semaine qu'aucun actif du panier ne s'effondre (FTT, leçon 126) ; garde-fou de liquidité testé et rejeté (leçon 154).
- Revolut X : refaire la comparaison des creux et le rejeu des rebonds chaque mois avec l'historique de bougies qui s'accumule (et en 1 min pour les mèches courtes).
- Revolut X : écart selon le jour (semaine contre week-end/fêtes) à partir de revolutx_carnet.csv après 2 semaines de mesures.
- Rebond : refaire le rejeu sur les bougies de 1 min de Revolut X à la première vraie exécution fictive (prix servi, minutes sous la limite).
- Pilote automatique : guide d'installation dès que l'utilisateur a choisi la machine ; puis 2 semaines en mode proposition, journal comparé chaque nuit à `rebond_plushaut_fictif.py`.
- Verser plus quand le marché baisse (« value averaging ») contre un versement mensuel fixe dans le PEA : plus de rendement, ou plus de regret ? S&P 500 depuis 1976.
- Coût réel des courtiers PEA pour un versement de 50 à 300 €/mois (frais par ordre en vigueur, à chercher sur leurs grilles officielles) : quel coût annuel en % ?
- Dérive après résultats (PEAD) : les actions qui battent fortement les attentes continuent-elles à monter les semaines suivantes ?
  Utiliser le skill `pead-screener` du dépôt si la clé FMP gratuite le permet, sinon les données Yahoo.


### Radar de tous les marchés (où est l'argent en ce moment ?)
- Chaque début de mois : relire `CARTE_DES_IDEES.md` et vérifier qu'aucune nouvelle leçon ne la contredit (mise à jour si besoin).

### Autres marchés
- « Pre-ECB drift » (Quantpedia) : les actions européennes montent-elles avant les réunions de la BCE ? Les dates de réunion ne sont pas disponibles sur les sources
  autorisées (le site de la BCE n'est pas accessible, seulement son API de données) : en attente d'une source.

### Informations hors marché (données alternatives)
- Ventes et achats des dirigeants de leur propre entreprise (déclarations publiques SEC, formulaire 4) : les achats groupés de dirigeants
  annoncent-ils une hausse ? Effet documenté (Lakonishok & Lee 2001) : vérifier s'il existe encore et s'il est exploitable via un ETF.
Règle : une information ne sert que si elle était CONNUE à la date de la décision (dates de publication réelles,
pas les dates des chiffres révisés) et si elle améliore un test hors échantillon. Sinon, c'est du bruit déjà dans les prix.
- Calendrier : réunions de la Fed et de la BCE, publications d'inflation (skill `economic-calendar-fetcher`) : volatilité
  anormale ces jours-là ? Faut-il éviter de passer des ordres juste avant ?

### Être opérationnel le jour du feu vert
- Tester `rapprochement.py` sur un VRAI export de relevé Kraken quand l'utilisateur en aura un (format à confirmer).

### Crypto
- Que deviennent les résultats si on décale l'heure de décision (clôture UTC à minuit contre 3h13 Paris, cours de Kraken) ? Sensibilité de la règle à l'heure.
