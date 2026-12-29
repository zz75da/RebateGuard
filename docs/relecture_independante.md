# Relecture indépendante

**Also taken out:** one manufacturer's name, marked "[name removed before publication]".

**Also taken out:** four 2009 threshold figures for two manufacturers. Each gap says "[threshold removed before publication]".

**Not word for word:** six average prices of one product were taken out. Each gap says "[price removed before publication]".

**Exploratoire, après verdict.** Un sous-agent qui n'a pas écrit le code a reçu le protocole, le code et les données jusqu'en 2012. Son rapport est reproduit tel quel plus bas. Seuls les niveaux de titre ont changé.

**Réserve :** il devait ignorer nos conclusions, mais son contexte de lancement contenait une partie des messages du projet. Ce n'était donc pas une relecture à l'aveugle.

## Réponses, critique par critique

| N° | Gravité selon lui | Réponse | Suite |
|---|---|---|---|
| 1 | Bloquante pour l'interprétation | **Accepté.** Le « plafond » n'est pas un maximum : B le dépasse en 2009 et 2012. L'arrêt suit la règle écrite, mais ce chiffre ne montre pas qu'aucune stratégie n'atteindrait 1 %. | Formulations corrigées partout ; verdict inchangé |
| 2 | Importante | **Accepté.** Les lectures à prix de décision dépassent 1 % quand le plafond a les mêmes tolérances que A. Sa version (b) relève seulement la capacité dans sa première ligne ; la nôtre relève aussi la part maximale, d'où 0,75 % au lieu de 0,67 %. | Les lectures sont affichées ensemble |
| 3 | Importante | **Accepté.** C'est un oubli par rapport au § 5 du protocole. | Valeur au prix de décision (0,98 %) et part de prix estimés ajoutées dans les analyses exploratoires |
| 4 | Importante | **Accepté en partie.** Corriger le biais moyen augmente bien le gain du plafond. Mais les prix estimés le favorisent aussi en 2009 : voir le registre. | Effets chiffrés dans les deux sens |
| 5 | Importante | **Accepté.** Même explication que la nôtre pour 2011. | Repris dans le registre |
| 6 | Importante | **Accepté.** | Variantes (a) et (b) |
| 7 | Importante | **Accepté, défaut réel de nos tests.** Quatre erreurs dans le calcul du plafond passaient inaperçues. | Test ajouté ; ces erreurs sont maintenant détectées |
| 8 | Importante | **Accepté.** Le protocole définit C et D ainsi. Effet sur leurs gains : non expliqué. | Limite affichée, rien de réglé de nouveau |
| 9 | Importante | **Accepté.** Le protocole signale les médianes et le fait que le plafonnement n'a presque rien changé. Il ne donnait pas l'écart entre volumes réels et prévus. | Affiché à côté des résultats de C et D |
| 10 | Importante | **Accepté.** Confirmé par notre propre test sur 36 combinaisons de constantes. | Affiché |
| 11 | Importante | **Accepté.** | Expliqué année par année dans le registre |
| 12 | Mineure | **Accepté.** | Les deux pourcentages sont donnés |
| 13 | Mineure | **Accepté.** Règle voulue par le protocole. | Signalé |
| 14 | Mineure | **Accepté.** Approximation, effet non mesuré. | Signalé |
| 15 | Mineure | **Accepté.** Les filtres n'étaient pas écrits. | Écrits dans le registre |
| 16 | Mineure | **Accepté.** Le plafond a depuis été recalculé par nous et par le relecteur ; C et D ne l'ont pas été. | Signalé |
| 17 | Mineure | **Pas de changement.** Deux conditionnements différents restent séparés. | Aucune |
| 18 | Mineure | **Accepté.** Conforme au protocole, effet non mesuré. | Signalé |

## Rapport du relecteur, tel quel

**Réserve sur mon indépendance.** Mon contexte de lancement contenait une copie des messages de l'utilisateur au coordinateur. J'y ai donc vu avant de commencer : 0,63 %, 593,6 M$, 21,4 M$, le biais de 2,05 %, l'écart de 6,6 points et le contrôle 8 en défaut. Tous mes chiffres viennent de mes propres exécutions, mais je n'étais pas aveugle aux conclusions.

**Conditions**
- `docs/parametres.json` est absent de la copie. J'ai pris les valeurs du protocole : dernière année, largeur 2, plafonnement, 50 scénarios, graine 0.
- Le code du projet n'a pas été modifié. Mes scripts sont dans `<temporary folder>/relecture/rev/` (s1 à s5, s3b, mut.py).
- C et D n'ont pas été lancées sur données réelles.

**En bref**
- Le calcul du plafond 1 est conforme au protocole et je le retrouve : A 593,566 M$, plafond 589,817 M$, gain 3,749 M$, soit 0,632 %.
- Sa définition est mauvaise : ce n'est pas un maximum. Le passage sous 1 % dépend de la table de prix et du traitement des dépassements.

### Critiques, de la plus grave à la moins grave

**1. BLOQUANTE pour l'interprétation : le « plafond 1 » ne borne rien, et B le bat deux années sur quatre.**
- Où : `etude.py` 83-103, protocole § 9 et § 13.
- Constat : le plafond choisit ses parts aux prix de décision, puis il est jugé aux prix d'évaluation. Il est optimal pour un autre coût que celui mesuré.
- Preuve (calcul, grille centrale, M$) :

| Année | A | B | Plafond 1 |
|---|---|---|---|
| 2009 | 79,87 | **78,24** | 78,81 |
| 2010 | 128,94 | 129,08 | 127,69 |
| 2011 | 182,58 | 182,46 | 182,41 |
| 2012 | 202,18 | **200,29** | 200,91 |

- Gain cumulé de B : 0,59 %, contre 0,63 % pour le plafond.
- Le protocole n'admet qu'une exception, le dépassement de capacité. L'écart de prix est une seconde cause, non annoncée.
- Effet : « plafond < 1 % » ne démontre pas qu'aucune stratégie n'atteindrait 1 %. L'arrêt reste conforme à la règle écrite, mais sa justification logique est faible.

**2. IMPORTANTE : le résultat change de côté du seuil selon des choix de lecture légitimes.**
- Où : `etude.py` 97-103.
- Preuve (calcul, cumul 2009-2012, grille centrale) :

| Lecture | Gain |
|---|---|
| Officielle | 0,632 % |
| (a) A exécutée avec les capacités du plafond, prix d'évaluation | 0,442 % |
| (b) Plafond ayant droit aux dépassements de A (capacité et part), prix d'évaluation | 0,674 % |
| Officielle, mais tout aux prix de décision | 0,981 % |
| (a) aux prix de décision | 0,941 % |
| (b) aux prix de décision, dépassement de capacité seul | **1,106 %** |
| (b) aux prix de décision, capacité et part | **1,398 %** |

- Seules les lectures à prix identiques isolent la valeur de connaître les volumes. La dernière, à prix et tolérances identiques, dépasse 1 %. Elle est généreuse pour le plafond : la part maximale relevée (jusqu'à 0,96 en 2010) s'applique à tous les produits.
- Dans cette lecture, le plafond coûte au plus autant que A chaque année : 86,80 / 88,29 ; 142,37 / 144,43 ; 186,05 / 188,27 ; 216,67 / 219,86. C'est cohérent.
- Sens : la définition officielle sous-estime la valeur des volumes par rapport à une lecture à prix identiques. Cela ne change pas la règle fixée à l'avance.

**3. IMPORTANTE : la « seconde lecture obligatoire » au prix de décision manque pour le critère d'arrêt.**
- Où : `etude.py` 98-103, contre protocole § 5.
- Constat : `plafonds()` ne produit ni le résultat au prix de décision, ni la part de prix estimés. `mesurer()` le fait pour A, B, C et D.
- Preuve : lecture. Les valeurs manquantes sont 0,981 % et une valeur évaluée avec un prix estimé de 34,5 M$ pour le plafond, contre 10,8 M$ pour A.
- Effet : le lecteur ne voit pas que le résultat double presque l'écart au seuil selon les prix.

**4. IMPORTANTE : l'estimation des prix défavorise le plafond et les optimisations.**
- Où : `preparation.py` 84-91, 282-284.
- Constat : le plafond s'écarte des fabricants réellement choisis, donc il est plus souvent jugé sur des prix estimés, surestimés en moyenne.
- Preuve : `prix_caches` donne un biais pondéré de +2,05 % au total, -2,33 % pour les fabricants « choisis » (prix de décision le plus bas) et +4,23 % pour les autres. En 2009, il est de +7,98 %.
- Effet mesuré, décisions inchangées, en multipliant les seuls prix estimés :

| Facteur | 0,90 | 0,95 | 1/1,0423 | 1/1,0205 | 1 | 1,05 |
|---|---|---|---|---|---|---|
| Gain | 0,956 % | 0,807 % | 0,772 % | 0,695 % | 0,632 % | 0,445 % |

- Sens : corriger le biais augmente le gain, sans atteindre 1 %, même à -10 %.
- Limite : le biais est mesuré sur des couples observés. Rien ne prouve qu'il vaut autant pour les couples jamais observés.

**5. IMPORTANTE : le plafond vise des seuils au dollar près, puis les manque quand les prix baissent.**
- Où : `etude.py` 95, `preparation.py` 72-81.
- Constat : les prix baissent chaque année, mais la décision garde le dernier prix connu sans tendance. Pour A, le rapport prix d'évaluation / prix de décision vaut 0,879, 0,850, 0,960 et 0,883.
- Preuve : le cumul prévu divisé par le seuil visé vaut exactement 1,000 pour un fabricant en 2009 et un autre en 2011 ([name removed before publication]). Tous deux manquent le palier visé. En 2012, deux fabricants le manquent aussi.
- Même cause probable pour les plafonds négatifs de 2011 (prudente -1,52 M$, forte -2,87 M$) : la remise y est plus faible que celle de A, de -0,74 et -2,10 M$. Aux prix de décision, ces deux cas sont positifs (+1,08 et +3,15 M$).
- Instabilité : viser les seuils avec 2, 5 ou 10 % de marge donne 0,638, 0,913 et 0,513 %. La variation n'est pas régulière, donc le résultat dépend du franchissement de quelques seuils.

**6. IMPORTANTE : les dépassements de A sont gratuits.**
- Où : `modele.py` 358-361, `evaluation.py` 10-18, protocole § 3.
- Preuve : en 2010, 21,41 M$ restent chez leur fabricant au-delà de la capacité, sans pénalité. La part maximale réalisée monte à 0,96. Le plafond de 2010 respecte des capacités relevées de 20 %. Avec ce même relèvement, A garde 2,49 M$ non placés et coûte 127,80 M$ au lieu de 128,94.
- Sens : donner à A les capacités du plafond baisse donc le gain (0,442 %). Laisser au plafond les dépassements de A l'augmente (0,674 %).

**7. IMPORTANTE : le contrôle bloquant du plafond n'existe pas, et les tests ne le protègent pas.**
- Où : `phase2b.py` 29-31 et 50-58, `etude.py` 170-190, `tests/test_etude.py` 38-41.
- Constat : la commande `plafond` donne le chiffre d'arrêt sans lancer le contrôle 8. Le 8a construit une autre « décision parfaite » et ne vérifie jamais les plafonds 1 et 2.
- `test_plafond_un_utilise_les_prix_de_decision_et_les_vrais_volumes` ne teste pas ce que dit son nom. Il vérifie seulement la présence des plafonds 1 et 2 et l'écart du solveur.
- Preuve : j'ai introduit 4 erreurs dans une copie de `etude.py`. `test_etude.py` passe à chaque fois (7 sur 7) :
- plafond 1 décidé aux prix d'évaluation ;
- plafond décidé avec les volumes prévus ;
- capacités du plafond multipliées par 100 ;
- formule du gain en % fausse, multipliée par 3.
- `outils/mutations.py` ne contient aucune erreur dans `etude.py` ni `evaluation.py`.
- Effet : aucun sur le chiffre actuel, que j'ai recalculé à part. Le contrôle 5 donne en revanche une assurance trop large.

**8. IMPORTANTE : C et D optimisent un coût différent de celui qui les juge.**
- Où : `modele.py` 109-110 (capacité tenue en moyenne seulement), 68-72 ; `etude.py` 66.
- Constat : dans les scénarios, l'excédent n'est ni déplacé ni bloqué. À l'évaluation, il l'est. Le « gain attendu » et les « pires cas » ignorent aussi cette règle.
- Preuve, avec les parts de A sur 500 nouveaux scénarios : la capacité est dépassée dans 66, 47, 78 et 78 % des cas (2009 à 2012). Le coût moyen change peu : 74,37 / 74,34 ; 76,57 / 76,82 ; 128,90 / 128,67 ; 179,20 / 181,02 M$.
- Effet : promesse faussée, jusqu'à 1 % en 2012 pour A. Pour C et D, un désavantage est un **soupçon**, non calculé.

**9. IMPORTANTE : les scénarios ne décrivent pas bien les volumes totaux.**
- Où : `preparation.py` 189-197, protocole § 7.
- Preuve (500 tirages, au prix de décision) :

| Année | Médiane / prévision | Réel / prévision |
|---|---|---|
| 2009 | 0,95 | 1,04 |
| 2010 | 0,76 | **1,69** |
| 2011 | 0,91 | 1,42 |
| 2012 | 0,89 | 1,06 |

- Le protocole l'admet pour 2010 et 2012. Il ne dit pas que sa correction n'a pas résolu le problème qu'elle visait, ni que le réel 2010 et 2011 est très au-dessus de la prévision.
- Sens probable : C et D sont poussées à se préparer à des volumes faibles (**soupçon**).

**10. IMPORTANTE : le critère n'a pas de marge et dépend de constantes choisies.**
- Où : protocole § 13, `preparation.py` 10-11.
- Preuve, hausse de capacité maximale modifiée, A et plafond redécidés :

| Hausse maximale | 1,4 | 1,5 | **1,6** | 1,7 | 2,0 | 3,0 |
|---|---|---|---|---|---|---|
| Gain | 0,588 % | 0,524 % | **0,632 %** | 0,340 % | 0,564 % | 0,332 % |

- La conclusion « sous 1 % » tient sur cette constante. Mais une contrainte plus souple donne parfois un gain plus faible, ce qui confirme la critique 1.
- Grille forte : 1,100 %. Prudente : -0,051 %. Le résultat dépend donc surtout des remises supposées.

**11. IMPORTANTE : le témoin sans remise est négatif chaque année.**
- Preuve : -0,093, -0,157, -0,648 et -0,266 M$, soit -0,190 % cumulé. Aux prix de décision : +0,124, -0,196, +0,162 et +1,036 M$, soit +0,169 %.
- Lecture : le changement de prix explique le signe en 2009, 2011 et 2012. En 2010, le témoin reste négatif aux prix de décision ; la cause vient alors des capacités, car A dépasse les siennes.
- Selon la règle de langage du protocole, ces -0,19 % viennent des prix et des contraintes, pas des paliers.

**12. MINEURE : dénominateur dilué.**
- Où : `evaluation.py` 14-16, protocole § 9.
- Constat : les 593,6 M$ sont le coût net de A pour tous les contrats, achats non arbitrables compris (144,9 M$ avant remise). Ce choix est conforme au protocole.
- Preuve : la valeur réellement arbitrée par A est de 466,8 M$ au prix d'évaluation, avant remise. Rapporté à elle, le gain est de 0,80 %. La conclusion ne change pas.

**13. MINEURE : A impose un relèvement de capacité à tous.**
- Où : `modele.py` 328-334.
- Preuve : en 2009, le relèvement de 10 % vient seulement de la règle A. Une solution existe sans relèvement. En 2010, les 20 % du plafond sont nécessaires, avec ou sans A.
- Conforme au protocole ; effet non mesuré.

**14. MINEURE : capacité dite « à prix constant », mais calculée en partie à prix courant.**
- Où : `preparation.py` 184 et 277, `phase2a.py` 62-67, protocole § 3.
- Constat : la hausse de référence est un rapport de valeurs courantes, malgré le commentaire de la ligne 62. La base non arbitrable réelle est aux prix de N. Lecture seule, effet non mesuré.

**15. MINEURE : filtre de calibration non écrit.**
- Preuve : je retrouve « 27 cas ; 1,04 / 1,21 / 1,57 » seulement en gardant les fabricants d'au moins 1 M$ en N-1. Sans filtre : 30 cas ; 0,98 / 1,19 / 1,58. La part médiane de 68 % suppose au moins deux fabricants livrés ; sinon elle est de 73 %.
- Effet faible, mais ces filtres doivent être écrits dans le protocole.

**16. MINEURE : la « réécriture indépendante » ne couvre pas tout.**
- Où : `verification.py`, `test_controles.py` 154-172.
- Constat : elle contrôle le coût de A et de B, pas le plafond, les gains cumulés, ni C et D. Elle reçoit aussi du code principal le périmètre (`libre`), les fabricants et le relèvement.

**17. MINEURE : produits identiques séparés par leur libellé.**
- Où : `donnees.py` 26 et 57.
- Preuve : abacavir, lamivudine, névirapine et zidovudine en solution existent « avec seringue » et sans. Ces variantes pèsent environ 4,8 M$ sur 2009-2012. Effet négligeable. Les séparer peut se défendre.

**18. MINEURE : fabricants anciens toujours admissibles.**
- Où : `preparation.py` 108-117.
- Preuve : couples admis dont le dernier prix date d'avant N-1 : 3 sur 31, 7 sur 39, 6 sur 51 et 9 sur 63. Exemple : Cipla, abacavir 300 mg, décision 2009 à [price removed before publication] d'après un prix de 2007, sans observation en 2009.
- Conforme au protocole. Un prix ancien et bas peut attirer A et l'optimisation à tort (**soupçon**).

### Vérifié et trouvé correct

- **Prix d'un produit**, recalculés depuis le CSV : abacavir 300 mg, décision 2009. Aurobindo [price removed before publication] puis [price removed before publication] ; Mylan [price removed before publication] puis [price removed before publication] ; Cipla estimé [price removed before publication] puis [price removed before publication].
- **Seuils** : Aurobindo 2009 à [threshold removed before publication] / [threshold removed before publication] / [threshold removed before publication], soit bien × 1,0 / 1,2 / 1,5. Le plancher de 1 % s'applique à Ranbaxy ([threshold removed before publication]).
- **Coût de A en 2009**, réécrit sans le code du projet : 79,873 M$, identique. Pour les quatre années, `verification.py` donne aussi le même coût (79,873 / 128,937 / 182,579 / 202,177).
- **Plafond 1**, réécrit avec un autre programme en nombres entiers : 78,815 / 127,687 / 182,409 / 200,906 M$, identique les quatre années. Pour 2010, j'ai repris le relèvement de 20 % du code.
- **Plafond 2** (vrais prix et volumes) : 2,641 % en centrale, positif chaque année et dans chaque grille.
- **Remise** : appliquée à tout le cumul, seuil atteint inclus. Conforme.
- **Fuites temporelles** : aucune trouvée. Le test de perturbation sur données réelles passe pour les quatre années.
- **Contrats** : la liste du code est celle du protocole chaque année. L'année 2006 ne change aucun prix de décision.
- **Chiffres du protocole retrouvés** : 53,6 % d'arbitrable en 2009, 50 à 66 % sur 2008-2012, -0,12 % quand la ligne double, volumes × 0,73 à × 2,38.
- **Prix entrepôt contre direct**, à produit, fabricant et année identiques : rapport médian 1,011 sur 156 cas. Pas de biais majeur.
- **Tests** : 55 réussis, 1 désactivé (il lit 2013 et après).

### Le critère d'arrêt est-il bien défini et bien calculé ?

- **Calcul : oui.** Il est conforme au protocole et reproduit à part.
- **Définition : non, si on le présente comme un maximum.** C'est le gain d'une décision qui connaît les volumes mais se trompe de prix, face à une règle A qui peut dépasser ses capacités.
- **Formulation défendable :** « avec ces remises supposées et ces prix de décision, connaître les volumes aurait rapporté 0,63 %, sous le seuil fixé à l'avance ». Il faut afficher à côté 0,98 % (prix de décision) et 1,40 % (prix et tolérances identiques).

### Non vérifié

- Gains, stabilité (0,11 %) et écarts de solveur de C et D sur données réelles.
- Choix de la prévision et de la largeur, couverture de 72 %.
- Contrôles 9a et 9b, sensibilités (FDA, OMS, même pays, décalage de 6 mois) : code lu, non exécuté sur données réelles.
- `outils/mutations.py` : lu, non lancé.
- `decisions.md` (cité mais absent de la copie), historique Git, étiquette `protocole-v1` et ordre réel des décisions.
- Exactitude des sources externes (Waning, OMS, page FDA) et des rattachements site-fabricant.
