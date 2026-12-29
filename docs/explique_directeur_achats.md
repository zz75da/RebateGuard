# Le projet expliqué à un directeur des achats

**La réponse en trois lignes.** Nous avons testé si un calcul par ordinateur répartit mieux les achats entre fabricants qu'une règle simple, quand des remises dépendent du montant annuel. Avec les remises supposées ici, un calcul qui connaît d'avance les vraies quantités ne fait gagner que 0,63 %, soit environ 0,9 million de dollars par an. C'était moins que la limite de 1 % fixée avant de commencer : nous n'avons donc pas lancé le test final.

## La question

Chaque année, un acheteur répartit ses volumes entre plusieurs fabricants. Certains accordent une remise si l'on dépasse un montant d'achat annuel. Faut-il investir dans un outil de calcul, ou une règle simple suffit-elle ?

## Ce qui est réel, ce qui est supposé

- **Réel :** des livraisons de médicaments contre le VIH à des pays aidés, avec leurs quantités, leurs prix et leurs fabricants. Les années 2006 à 2008 servent d'historique. La comparaison porte sur 2009 à 2012. Les années 2013 et 2014 existent, mais nous les avions réservées au test final et elles n'ont pas été utilisées.
- **Supposé : les remises.** Nos données ne contiennent aucun contrat. Nous avons imaginé des remises de 2, 3 ou 5 %, obtenues quand les achats de l'année atteignent une fois, 1,2 fois ou 1,5 fois ceux de l'année précédente. Une hausse de 50 % est forte, mais ces achats ont grandi très vite : environ un cas sur quatre a fait autant ou plus, de 2008 à 2012.
- **Supposé aussi : ce que chaque fabricant peut livrer.** Nous avons fixé un maximum de 1,6 fois ses ventes de l'année précédente. Ce n'est pas un maximum déclaré.

## Ce que nous avons comparé

- **La règle simple :** pour chaque produit, prévoir de donner 70 % au fabricant le moins cher et le reste au suivant. Si la demande réelle dépasse ce que tous peuvent livrer, l'excédent reste chez son fabricant, sans pénalité.
- **Le calcul bien informé :** il connaît à l'avance les vraies quantités de l'année, mais pas les prix de l'année. Il cherche le meilleur équilibre entre prix bas et remises. Aucun outil du commerce ne peut faire cela : c'est un repère.

## Le résultat

| Comparaison | Économie |
|---|---|
| **Résultat officiel** | **0,63 %**, soit 3,75 millions sur les 593,6 millions que coûte la règle simple en quatre ans |
| La règle simple doit respecter les mêmes maximums de livraison que le calcul | 0,46 % |
| Le calcul a droit aux mêmes dépassements que la règle simple | 0,75 % |

**Ce gain vient surtout du fait de calculer, pas de connaître les quantités.** Un calcul qui n'a que les chiffres de l'année précédente atteint déjà 0,59 %. Mais ce gain est fragile : il disparaît si l'on retire un seul de certains produits ou fabricants.

Les trois résultats du tableau sont sous 1 %. La décision d'arrêter vient de la première ligne seule et ne dépend pas des deux autres, calculées après coup.

**Pourquoi 1 % ?** C'est un choix de notre part, pas un calcul : en dessous, nous estimions que le gain se perdrait dans l'incertitude sur les prix. Avec le coût réel d'un outil, votre limite pourrait être différente.

**Le gain n'est pas régulier :** 1,3 % en 2009, 1,0 % en 2010, 0,1 % en 2011 et 0,6 % en 2012.

## La réserve la plus importante

**L'incertitude sur les prix est aussi grande que le gain.** Quand un fabricant n'a rien vendu une année, son prix est estimé. Cela concerne environ 7 % des achats arbitrés par le calcul, avec des erreurs de plusieurs pour cent. En simulant ces erreurs, l'économie va le plus souvent de 0 à 1,1 %.

## Pourquoi si peu ?

**Le calcul trouve des économies sur le papier, puis les prix changent.** À règles égales, voici ce qui se passe, en millions de dollars sur quatre ans :

| Étape | Montant |
|---|---|
| Avantage du calcul, aux prix connus au moment de décider | 9,1 (environ 1,4 %) |
| Perdu parce que les prix ont changé entre la décision et l'achat | -4,7 |
| **Économie obtenue** | **4,4 (0,75 %)** |

Les 1,4 % dépassent la limite, mais personne ne les a gagnés : ils n'existent qu'avec des prix qui n'ont pas tenu.

**Comment le calcul peut-il battre une règle qui choisit déjà le moins cher ?** La règle traite les produits un par un. Quand le fabricant le moins cher est plein, les produits suivants se rabattent sur un fabricant plus cher. Le calcul regarde tous les produits ensemble, et regroupe assez d'achats pour déclencher davantage de remises.

**Un exemple.** En 2011, le calcul vise chez un fabricant environ 77 millions d'achats, tout juste le montant de la meilleure remise. Les prix baissent d'environ 2,4 %, et les achats ne valent plus qu'environ 75 millions. La remise tombe de 5 % à 3 % sur toute l'année. La facture baisse quand même un peu, de 0,3 million [amounts removed before publication]. Mais si le seuil avait été franchi, elle aurait encore baissé de 1,5 million.

## Ce que cela suggère pour un acheteur

**Notre recommandation : garder la règle simple, et vérifier à part les contrats proches d'un seuil.** Des méthodes plus savantes, qui simulent de nombreux niveaux de demande, n'ont pas fait mieux qu'un calcul simple sur ces données et avec ces remises.

1. **Estimer d'abord ce qu'un outil pourrait rapporter sur vos propres contrats.** Il faut vos seuils, vos taux et vos volumes.
2. **Repérer les contrats où vous finissez près d'un seuil.** Vérifier l'effet d'une baisse de prix sur la remise. Notre exemple ne suffit pas pour recommander une marge précise.
3. **Ne pas figer les prix.** À produit et fabricant identiques, le prix a baissé dans 86 % des cas d'une année à l'autre, de 4,5 % pour le cas du milieu (2009 à 2012). Avec un prix figé, vous seriez le plus souvent resté au-dessus du marché. Prévoir plutôt une **clause de révision des prix**, et **redemander les prix juste avant d'engager les volumes**.
4. **Discuter de seuils en quantité plutôt qu'en valeur.** Une baisse de prix ne ferait plus perdre la remise. C'est une piste, nous ne l'avons pas testée.

## Ce que ce résultat ne dit pas

- **Il ne dit pas qu'un outil de calcul est inutile.** Il aurait suffi de remises environ 1,3 à 1,4 fois plus fortes pour atteindre 1 %. La conclusion dépend donc beaucoup des remises supposées.
- **Le calcul bien informé n'est pas la meilleure décision possible.** Il ignore les prix de l'année. Un calcul moins bien informé a même fait mieux que lui en 2009 et en 2012.
- **Il ne vaut pas pour tous les achats.** Il porte sur des médicaments génériques, avec peu de fabricants et des volumes en forte croissance.
- **Nous observons des livraisons, pas des commandes.** Une partie des achats a pu être décidée l'année précédente et comptée dans la mauvaise année.
