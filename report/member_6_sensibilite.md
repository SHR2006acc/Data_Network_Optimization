# Analyse de sensibilité (membre 6)

## 1. Objectif et méthode

Cette partie étudie la robustesse de la solution aux variations des données économiques et physiques du réseau. Le flot maximal et la coupe minimale sont calculés avec NetworkX, indépendamment des modules des autres membres. Le programme linéaire de marge est résolu avec SciPy (algorithme HiGHS), avec les contraintes de capacité, de conservation du flot et de livraison minimale de 225 Go/h. Chaque scénario modifie une seule donnée à la fois, à partir du réseau de référence (`data/network.csv`, non modifié).

## 2. Référence

Le flot maximal vaut 379 Go/h. La coupe minimale comprend les cinq arcs sortant de la source (S-D01 à S-D05), dont les capacités totalisent 379 Go/h. Le goulot est donc à l'entrée du réseau, et non dans les niveaux intermédiaires.

Le programme de marge livre exactement le minimum contractuel, soit 225 Go/h, pour une marge de −935 €/h (−22 440 €/jour sur 24 h). Ce résultat est cohérent avec la solution du membre 4.

## 3. Sensibilité au prix et aux coûts

| Scénario | Prix (€) | Coûts | Débit livré (Go/h) | Marge (€/h) | Marge (€/jour) |
|---|---|---|---|---|---|
| Référence | 25,0 | ×1,00 | 225 | −935,0 | −22 440 |
| Prix −10 % | 22,5 | ×1,00 | 225 | −1 497,5 | −35 940 |
| Prix +10 % | 27,5 | ×1,00 | 225 | −372,5 | −8 940 |
| Coûts +10 % | 25,0 | ×1,10 | 225 | −1 591,0 | −38 184 |

Le débit livré ne change dans aucun scénario : seule la marge varie. Une variation de 10 % du prix déplace la marge de 562,5 €/h, soit 225 × 2,5. Une hausse de 10 % des coûts réduit la marge de 656 €/h, soit 10 % du coût de transport.

La marge reste négative dans tous les scénarios testés. Le prix de seuil, pour lequel la marge au minimum contractuel s'annule, est d'environ 29,16 €/unité (coût de transport de 6 560 €/h divisé par 225 Go/h), soit une hausse de 17 % du prix actuel. Au-delà de ce seuil, chaque unité supplémentaire reste non rentable tant que son coût marginal (36 €) dépasse le prix. Le modèle n'a donc aucun intérêt économique à livrer plus que le minimum contractuel au prix actuel.

## 4. Sensibilité aux capacités

Pour chaque arc, on a simulé une panne (capacité nulle), une baisse de 10 % et une hausse de 10 %. Seuls les cinq arcs sources modifient le flot maximal : la panne de S-D01 le réduit de 86 Go/h, celle de S-D02 de 83 Go/h, S-D05 de 82 Go/h, S-D03 de 66 Go/h et S-D04 de 62 Go/h. Les autres arcs n'ont aucun effet, car la coupe minimale ne passe que par la source.

L'hypothèse de capacités constantes est donc forte : en pratique, une panne ou une dégradation de liaison peut toucher n'importe quel arc. Les résultats montrent néanmoins que le réseau est sensible surtout à ses entrées.

## 5. Robustesse du renforcement

Avec le budget de 8 000 € par jour, soit 200 unités de capacité à 40 € chacune, on a testé les 1 001 répartitions possibles sur les arcs source (par pas de 20 unités). Le meilleur gain est de +200 Go/h, atteignant un débit de 579 Go/h. Plusieurs répartitions atteignent ce maximum (par exemple 180 unités sur S-D01 et 20 sur S-D02). Le gain ne dépend donc pas d'un choix précis d'arcs : il est robuste à la répartition du budget, tant que les arcs renforcés sont ceux de la source.

## 6. Limites et recommandations

Les résultats reposent sur trois hypothèses à confirmer en équipe : le coût de transport est compté par arc et par unité puis additionné sur le chemin, le fonctionnement se fait sur 24 h par jour, et une unité correspond à un Go. Si l'une d'elles change, les marges changent, mais le classement des arcs critiques ne devrait pas se modifier.

Recommandations :
1. Renforcer en priorité les arcs de la source, qui limitent tout le flot.
2. Ne pas investir dans les niveaux intermédiaires pour augmenter le débit maximal, puisqu'ils n'apparaissent pas dans la coupe minimale.
3. Revoir le prix de vente ou les coûts de transport avant toute décision d'extension : au prix actuel, la chaîne perd de l'argent même au minimum contractuel.