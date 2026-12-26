# Projet 19 — Partie 1 : Flot Maximal (Edmonds-Karp) & Coupe Minimale

Ce dossier contient l'ensemble des scripts Python, des données d'entrée et des résultats générés pour la résolution du problème de flot maximal et de coupe minimale sur le réseau du Projet 19.

---

## 1. Contenu du dossier

| Fichier | Rôle |
| :--- | :--- |
| `edmonds_karp.py` | Implémentation de l'algorithme d'Edmonds-Karp (parcours BFS) calculant le flot maximal, les 15 chemins augmentants et le graphe résiduel. |
| `min_cut.py` | Extraction de la coupe minimale (X, X_bar) depuis le graphe résiduel, vérification du théorème flot-max / coupe-min et identification des arcs critiques. |
| `network.csv` | Données topologiques du réseau (113 arcs orientés, capacités en Go/h, coûts unitaires en EUR/Go). |
| `parameters.json` | Paramètres contractuels et économiques du projet. |
| `resultats_flots_arcs.csv` | Tableau complet des 113 arcs après exécution (flot affecté, capacité résiduelle, saturation, appartenance à la coupe minimale). |
| `resultats_synthese.json` | Export structuré (JSON) des indicateurs clés, des 15 itérations BFS et de la partition de coupe minimale. |
| `sortie_execution.txt` | Trace brute de l'exécution console des deux scripts Python. |

---

## 2. Exécution des scripts

Aucune bibliothèque externe n'est requise (uniquement la bibliothèque standard Python 3). Placez-vous dans le dossier et exécutez :

```bash
python edmonds_karp.py
python min_cut.py
```

---

## 3. Synthèse des résultats obtenus

### A. Débit maximal (Edmonds-Karp)
- Architecture du réseau : 30 nœuds (S, D01..D05, K01..K12, V01..V11, T) et 113 arcs.
- Débit maximal (v*) : 379 Go/h (atteint en 15 augmentations BFS).
- Conformité contractuelle : La capacité maximale dépasse la livraison minimale exigée (225 Go/h) de +154 Go/h.

### B. Coupe minimale et arcs critiques
- Partition minimale :
  - X = {S}
  - X_bar = V \ {S} (29 sommets)
- Capacité de la coupe minimale : 86 + 83 + 66 + 62 + 82 = 379 Go/h = v*.
- Les 5 arcs critiques (goulot d'étranglement absolu) :
  1. S -> D01 : 86 Go/h (9 EUR/Go)
  2. S -> D02 : 83 Go/h (11 EUR/Go)
  3. S -> D03 : 66 Go/h (13 EUR/Go)
  4. S -> D04 : 62 Go/h (15 EUR/Go)
  5. S -> D05 : 82 Go/h (17 EUR/Go)

### C. Comparaison Ford-Fulkerson vs Edmonds-Karp
- Résultats : Les deux algorithmes trouvent la même valeur de flot maximal (379 Go/h) et la même coupe minimale, mais Edmonds-Karp garantit des chemins les plus courts en nombre d'arcs (4 arcs ici) via BFS.
- Complexité :
  - Ford-Fulkerson (DFS) : O(m * |f*|) — pseudo-polynomiale (dépend de la valeur du flot / des capacités).
  - Edmonds-Karp (BFS) : O(n * m^2) — fortement polynomiale (indépendante des capacités).
