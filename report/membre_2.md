*ENSAM Casablanca — Filière IAGI · Recherche Opérationnelle (2026–2027) · Encadrement : Pr. Abdessamad KAMOUSS*

# Chapitre II — Algorithme de Ford-Fulkerson : Calcul du flot maximal

**Projet 19 : Chaîne de données (flot maximal et coupe minimale) · Lot de travail 02/06 — Membre 2**

## 1. Modélisation mathématique

Le réseau de transport est représenté par un graphe orienté pondéré $G = (V, A, u)$ comportant 30 nœuds répartis en cinq niveaux — la source S, 5 nœuds d'entrée (D01 à D05), 12 serveurs de traitement (K01 à K12), 11 services consommateurs (V01 à V11) et le puits T — reliés par 113 arcs orientés de capacités entières positives $u_{ij}$ (en Go/h).

Le problème de flot maximal consiste à déterminer un flot $f = (f_{ij})_{(i,j) \in A}$ maximisant le débit total $F$ acheminé de S vers T :

- **Objectif :**

$$\max F = \sum_{j:(S,j) \in A} f_{Sj} - \sum_{i:(i,S) \in A} f_{iS}$$

- **Capacité :**

$$0 \le f_{ij} \le u_{ij}, \quad \forall (i,j) \in A$$

- **Conservation :**

$$\sum_{i:(i,v) \in A} f_{iv} = \sum_{j:(v,j) \in A} f_{vj}, \quad \forall v \in V \setminus \{S, T\}$$

À un flot $f$ donné, on associe le graphe résiduel $G_f$ dans lequel chaque arc $(i,j) \in A$ génère un arc direct de capacité résiduelle $r_{ij} = u_{ij} - f_{ij}$ et un arc inverse $(j,i)$ de capacité résiduelle $r_{ji} = f_{ij}$. Un chemin augmentant $P$ de S à T dans $G_f$ permet d'augmenter le flot de $\Delta f = \min_{(i,j) \in P} r_{ij}$. Les capacités étant entières, chaque itération augmente le flot d'au moins 1 Go/h, d'où une complexité dans le pire cas en $O(|A| \cdot F_{max})$.

## 2. Algorithme implémenté (DFS itératif)

La recherche de chemin augmentant est réalisée par un parcours en profondeur (DFS) itératif avec tri lexicographique des listes d'adjacence afin de garantir une exécution déterministe.

```text
Entrée : Graphe orienté G = (V, A, u), source S, puits T
Sortie : Flot maximal F_max, flots f[i][j], journal des augmentations

1. Pour tout (i, j) ∈ A : r[i][j] ← u[i][j] ; r[j][i] ← 0
2. F_max ← 0
3. Tant que DFS(G_r, S, T) retourne un chemin augmentant P (avec r[i][j] > 0) :
     a. Δf ← min { r[i][j] | (i, j) ∈ P }
     b. Pour chaque arc (i, j) ∈ P :
          r[i][j] ← r[i][j] − Δf
          r[j][i] ← r[j][i] + Δf
     c. F_max ← F_max + Δf
4. Pour tout (i, j) ∈ A : f[i][j] ← max(0, u[i][j] − r[i][j])
5. Retourner F_max, f
```

## 3. Validation sur exemple manuel (rôle des arcs inverses)

Sur le graphe test à 4 nœuds (S, A, B, T) et 5 arcs de capacité 10 — (S, A), (S, B), (A, B), (A, T), (B, T) — l'algorithme valide le fonctionnement des arcs inverses en deux itérations :

| Itération | Chemin augmentant (DFS) | Δf (Go/h) | Flot cumulé | Action sur le graphe résiduel |
|---|---|---|---|---|
| 1 | S → A → B → T | 10 | 10 | Sature (S,A), (A,B), (B,T) ; crée l'arc inverse (B,A) de capacité 10 |
| 2 | S → B → A → T | 10 | 20 | Emprunte l'arc inverse (B,A) ; annule le flot sur (A,B) et route vers (A,T) |

Le flot final obtenu est f(S,A) = 10, f(A,T) = 10, f(S,B) = 10, f(B,T) = 10, f(A,B) = 0, soit $F_{max}$ = 20 Go/h. Sans arc inverse, la recherche s'arrêterait à un flot sous-optimal de 10 Go/h.

## 4. Architecture logicielle et tests

Le code livré respecte le contrat de données de l'équipe : lecture de `network.csv` (source, target, capacity, cost) et export dans `ford_fulkerson_flows.csv` avec la colonne `flow`.

- `ford_fulkerson.py` : classe `FordFulkersonSolver` (graphe résiduel, DFS itératif, suivi des itérations), fonction `validate_flow` (contrôle de non-négativité, capacités et conservation sur les 28 nœuds intermédiaires) et `compare_with_networkx`.
- `test_ford_fulkerson.py` : 5 tests unitaires et d'intégration pytest (graphe diamant avec arc inverse, graphe à 6 nœuds, graphe déconnecté, détection de flots invalides et exécution complète sur les 113 arcs du Projet 19).

## 5. Résultats numériques sur le réseau réel (Projet 19)

### 5.1 Synthèse et validation croisée avec NetworkX

| Indicateur | Résultat obtenu | Vérification / Statut |
|---|---|---|
| Taille du réseau (nœuds / arcs orientés) | 30 / 113 | Conforme au cahier des charges |
| Flot maximal — Ford-Fulkerson (DFS) | 379 Go/h | Optimal |
| Flot maximal — NetworkX (`maximum_flow`) | 379 Go/h | Écart absolu = 0,000000 Go/h |
| Nombre d'augmentations (itérations DFS) | 20 itérations | 17 itérations utilisent des arcs inverses |
| Temps d'exécution (Ford-Fulkerson / NetworkX) | 0,812 ms / 3,681 ms | Exécution déterministe |
| Violations de capacité et non-négativité | 0 / 113 arcs | Valide |
| Violations de conservation (28 nœuds interm.) | 0 / 28 nœuds | Valide (379 Go/h sortant = 379 Go/h entrant) |
| Minimum contractuel (225 Go/h) | Respecté | Marge technique : +154 Go/h |
| État des arcs (actifs / saturés / nuls) | 41 / 15 / 72 | Total : 113 arcs |
| Utilisation globale (flot cumulé / capacité cumulée) | 1 516 / 7 924 Go/h | Taux global : 19,13 % |

### 5.2 Répartition de la charge par niveau topologique

| Niveau | Arcs | Capacité (Go/h) | Flot (Go/h) | Actifs | Saturés | Utilisation |
|---|---|---|---|---|---|---|
| S → D (Sources d'entrée) | 5 | 379 | 379 | 5 | 5 | 100,00 % |
| D → K (Entrées → Serveurs) | 32 | 2 363 | 379 | 13 | 3 | 16,04 % |
| K → V (Serveurs → Services) | 65 | 4 575 | 379 | 15 | 2 | 8,28 % |
| V → T (Services → Puits) | 11 | 607 | 379 | 8 | 5 | 62,44 % |

### 5.3 Débits en sortie de source (S → D) et en entrée de puits (V → T)

| Arc S → D | Flot / Cap. | Taux |
|---|---|---|
| S → D01 | 86 / 86 | 100,0 % |
| S → D02 | 83 / 83 | 100,0 % |
| S → D03 | 66 / 66 | 100,0 % |
| S → D04 | 62 / 62 | 100,0 % |
| S → D05 | 82 / 82 | 100,0 % |
| **Total S → D** | **379 / 379** | **100,0 %** |

| Arc V → T | Flot / Cap. | Taux |
|---|---|---|
| V01 → T | 80 / 80 | 100,0 % |
| V02 → T | 58 / 58 | 100,0 % |
| V03 → T | 54 / 54 | 100,0 % |
| V04 → T | 79 / 79 | 100,0 % |
| V05 → T | 37 / 37 | 100,0 % |
| V06 → T | 16 / 37 | 43,2 % |
| V07 → T | 18 / 45 | 40,0 % |
| V08 → T | 0 / 66 | 0,0 % |
| V09 → T | 0 / 62 | 0,0 % |
| V10 → T | 37 / 55 | 67,3 % |
| V11 → T | 0 / 34 | 0,0 % |
| **Total V → T** | **379 / 607** | **62,4 %** |

### 5.4 Journal des 20 augmentations DFS

| Itér. | Δf | Cumul | Chemin augmentant P |
|---|---|---|---|
| 1 | 67 | 67 | S → D01 → K01 → V01 → T |
| 2 | 13 | 80 | S → D01 → K02 → V01 → T |
| 3 | 6 | 86 | S → D01 → K02 → V01 → K01 → V06 → T |
| 4 | 40 | 126 | S → D02 → K01 → D01 → K02 → V03 → T |
| 5 | 20 | 146 | S → D02 → K01 → D01 → K02 → V05 → T |
| 6 | 7 | 153 | S → D02 → K01 → D01 → K04 → V03 → T |
| 7 | 6 | 159 | S → D02 → K01 → V01 → K02 → D01 → K04 → V03 → T |
| 8 | 10 | 169 | S → D02 → K01 → V06 → T |
| 9 | 30 | 199 | S → D03 → K01 → D02 → K03 → V02 → T |
| 10 | 28 | 227 | S → D03 → K02 → D01 → K01 → D02 → K03 → V02 → T |
| 11 | 8 | 235 | S → D03 → K02 → D01 → K01 → D02 → K03 → V04 → T |
| 12 | 1 | 236 | S → D04 → K01 → D01 → K04 → V03 → T |
| 13 | 17 | 253 | S → D04 → K01 → D01 → K04 → V05 → T |
| 14 | 18 | 271 | S → D04 → K01 → D01 → K08 → V07 → T |
| 15 | 17 | 288 | S → D04 → K01 → D02 → K05 → V02 → K03 → V04 → T |
| 16 | 9 | 297 | S → D04 → K01 → D03 → K05 → V02 → K03 → V04 → T |
| 17 | 21 | 318 | S → D05 → K01 → D03 → K07 → V04 → T |
| 18 | 24 | 342 | S → D05 → K01 → D04 → K07 → V04 → T |
| 19 | 11 | 353 | S → D05 → K02 → D01 → K01 → D04 → K07 → V10 → T |
| 20 | 26 | 379 | S → D05 → K02 → D01 → K01 → D04 → K11 → V02 → K03 → V10 → T |

## 6. Interprétation technique

1. **Goulot d'étranglement en entrée :** Les 5 arcs sortants de la source (S → D01..D05) totalisent 86 + 83 + 66 + 62 + 82 = 379 Go/h et sont tous saturés à 100 %. Aucun débit supérieur à 379 Go/h n'est techniquement réalisable sans renforcer au moins un de ces arcs. Les niveaux intermédiaires (D → K à 16,04 % et K → V à 8,28 %) présentent une large réserve de capacité.
2. **Arcs saturés vs coupe minimale :** La solution compte 15 arcs saturés (S → D01..D05, D02 → K03, D04 → K07, D05 → K01, K01 → V01, K02 → V03, V01 → T..V05 → T), mais seuls les 5 arcs sortants de S forment la coupe minimale de capacité 379 Go/h.
3. **Limite économique :** Ford-Fulkerson maximise uniquement le volume (379 Go/h, soit +154 Go/h au-dessus du minimum contractuel de 225 Go/h) sans intégrer les coûts de transport. Cette affectation génère un coût de transport de 17 109 €/h pour un revenu de 9 475 €/h (25 € × 379), soit une marge de −7 634 €/h (−183 216 €/jour sur 24 h), ce qui justifie l'optimisation économique par programmation linéaire au Chapitre IV.
