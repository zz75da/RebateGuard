# Le projet expliqué à un directeur des achats

*Le verdict a été fixé avant les analyses complémentaires. Les éléments marqués « exploratoire » sont venus après et ne le changent pas.*

## La question

Chaque année, un acheteur répartit ses volumes entre plusieurs fabricants. Certains promettent une remise si l'on dépasse un montant d'achat annuel. Faut-il investir dans un outil de calcul pour mieux répartir ces volumes, ou une règle simple suffit-elle ?

## Ce qui est réel, ce qui est supposé

- **Réel :** des livraisons de médicaments contre le VIH à des pays aidés, de 2006 à 2012, avec leurs quantités, leurs prix et leurs fabricants.
- **Supposé :** les remises. Nos données ne contiennent aucun contrat. Nous avons imaginé des remises de 2, 3 ou 5 %, obtenues quand les achats de l'année atteignent une fois, 1,2 fois ou 1,5 fois ceux de l'année précédente.

Nous testons donc une méthode de décision. Nous ne disons pas que ces remises ont existé.

## Ce que nous avons comparé

- **La règle simple :** pour chaque produit, donner 70 % au fabricant le moins cher et le reste au suivant, tant qu'ils peuvent livrer.
- **Le calcul bien informé :** une répartition calculée par ordinateur, à qui l'on donne à l'avance les vraies quantités de l'année. Il cherche le meilleur équilibre entre prix bas et remises. Il ne connaît pas les prix de l'année, seulement les derniers prix connus.

Aucun acheteur ne connaît les quantités à l'avance. C'est volontaire : si un calcul aussi bien informé rapporte peu, un outil réel, moins bien informé, a peu de raisons de justifier son coût.

## Le résultat

Avant de calculer, nous avions fixé une limite : sous 1 % d'économie, on s'arrête.

**Avec des remises supposées de 2 à 5 %, connaître parfaitement les volumes n'aurait rapporté que 0,63 % sur 2009-2012, sous le seuil fixé à l'avance.** Cela représente 3,75 millions de dollars sur 593,6 millions d'achats, remises déduites. Nous nous sommes donc arrêtés. Les années 2013 et 2014, gardées pour un test final, n'ont pas été utilisées.

## Pourquoi si peu ?

Sur les quatre années, par rapport à la règle simple :

| Ce qui change | Effet, en millions de dollars |
|---|---|
| Prix d'achat plus bas, aux prix connus au moment de décider | +3,4 |
| Remises supplémentaires | +5,7 |
| Le calcul doit respecter les limites de livraison des fabricants, que la règle simple dépasse parfois | -2,8 |
| Les prix ont changé entre la décision et l'achat | -2,5 |
| **Total** | **+3,75** |

Les effets sont arrondis. Le calcul trouve donc de vraies économies, mais il en perd plus de la moitié en route.

**Un exemple.** En 2011, le calcul vise pour un fabricant exactement le montant qui donne la meilleure remise : environ 77 millions [amounts removed before publication]. Les prix de ce fabricant baissent ensuite de 2,4 %. Les achats n'atteignent plus qu'environ 75 millions, et la remise passe de 5 % à 3 % **sur tous les achats de l'année**. Une baisse de prix fait ainsi perdre 1,6 million de remise.

## Ce que cela suggère pour un acheteur

1. **Avant d'acheter ou de construire un outil, estimer ce qu'il pourrait rapporter dans un cas très favorable.** Ce calcul est rapide et peut éviter un projet inutile.
2. **Ne pas viser un seuil de remise au plus juste.** Garder une marge, ou négocier un seuil en quantité plutôt qu'en valeur.
3. **Regarder d'abord le niveau des remises.** Exploratoire : dans nos données, il faudrait des remises environ 1,3 à 1,4 fois plus fortes pour que ce calcul bien informé atteigne 1 %.

## Ce que ce résultat ne dit pas

- Il ne dit pas que les outils de calcul sont inutiles. Avec des remises plus fortes, d'autres produits ou d'autres contrats, la réponse peut changer.
- Il ne donne pas la limite absolue des économies. La règle simple dépasse parfois les limites de livraison, ce que le calcul n'a pas le droit de faire. Quand on les met à égalité, on obtient entre 0,46 % et 0,75 %, toujours sous 1 %.
- Nous observons des livraisons, pas des commandes aux fabricants.
- Quand un fabricant n'a rien vendu une année, son prix est estimé. Cette estimation se trompe de quelques pour cent, ce qui est du même ordre que le gain.
