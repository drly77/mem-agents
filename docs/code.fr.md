# Chercher dans le code : `mem code`

*English: [code.en.md](code.en.md) · [retour au README](../README.fr.md)*

```
mem code "où vérifie-t-on que le certificat HTTPS va expirer"   # dans le dépôt git courant
mem code --vite "verrou de la boîte"                           # sans reclasseur
mem code --depot ~/projets/app --dans app/services "envoi programmé"
mem code --indexer                                              # tout indexer d'un coup
```

La même recherche que pour les notes (mots, sens, reclasseur), sur le code d'un dépôt. Un agent
qui cherche « où est le code qui fait X » sans en connaître les noms enchaîne d'habitude des `grep` au jugé ;
`mem code` lui donne les fichiers et les lignes à lire.

Ce qui est lu : les fichiers suivis par git (`.py`, `.yaml`, `.yml`, `.sh`, `.js`, `.ts`, `.toml`,
`.html`) ; hors dépôt git, l'arborescence sans dossiers cachés ni dépendances (`node_modules`,
`venv`…). Jamais de lien symbolique, de fichier minifié (`.min.`) ni de fichier de plus de 1 Mo. Le
Python est découpé par fonction, classe et méthode (décorateurs compris), le reste par blocs ; les
petits morceaux voisins sont regroupés jusqu'à 1 500 caractères environ. Le code est indexé tel
quel, sans le filtre de secrets des notes : l'index ne contient rien que le dépôt ne montre déjà
(hors dépôt git, un fichier de secrets qui n'est pas caché serait lu ; donnez alors `--depot` sur le
seul dossier du code).

L'index est à part (`~/.local/share/mem/<dépôt>.code.db`, 0600) et se met à jour à la recherche
suivante quand un fichier change. La première fois, le sens est long : environ 6 minutes pour 200
fichiers. Un worktree git a son propre index des mots mais reprend les vecteurs du dépôt principal :
il est prêt en quelques secondes.

Mesuré sur une application de 200 fichiers (Python et YAML), avec deux jeux de 40 questions « où
est le code qui… », formulées sans les noms du code :

- **jeu 1** : écrit par l'agent qui a développé `mem code`, en lisant le code ; il a servi à régler
  le reclasseur (20 passages de 600 caractères) ;
- **jeu 2** : écrit ensuite par un autre agent, sur d'autres fichiers, d'après leurs docstrings,
  sans voir les résultats. Plus de reformulations : il est plus dur (`grep` y tombe à 0,26).

Chiffre donné : le MRR, moyenne de 1/rang du premier bon fichier (1 = toujours en tête ; une
question sur 40 pèse environ 0,02).

| | jeu 1 | jeu 2 |
|---|---|---|
| `grep` mécanique des mots de la question | 0,34 | 0,26 |
| **memtomem** 0.7.12 (hybride, bge-m3) | 0,75 | 0,78 |
| **memtomem** + le reclasseur de mem | 0,91 | 0,93 |
| `mem code --vite` | 0,87 | 0,78 |
| `mem code` | 0,94 | 0,90 |

Sur le jeu 2, `mem code` rate 3 questions que **memtomem** rattrape en partie : des reformulations
sans aucun mot commun avec le code (« un cadenas posé sur le disque » pour un verrou de fichier). Le
bon fichier n'entre alors pas dans les 20 candidats que mem donne au reclasseur, qui ne peut donc
pas le remonter. Sur le jeu 1, c'est l'inverse ; en moyenne, `mem code` et **memtomem** avec notre
reclasseur se valent (0,92).

**Et graphify ?** **graphify** fait un autre travail : il transforme un dossier (code, documents, images…) en
un **graphe de connaissances** que l'on interroge, par exemple pour **comprendre l'architecture** d'un code
que l'on découvre (ce sont ses propres termes) ; `mem code` sert à **trouver le fichier** qui fait quelque
chose. Les deux se complètent, comme **Obsidian** et `mem` pour les notes : Obsidian sert à écrire et relier
les notes, `mem` à y retrouver la bonne. Nous avons quand même posé nos 80 questions « où est le code qui… » à
`graphify query` (0.4.23, graphe construit par `graphify update`, sans modèle de langue ; son mode enrichi par
un modèle de langue n'a pas été essayé) : sa réponse est un morceau du graphe, pas une liste de fichiers
classés, et elle menait rarement au bon fichier (en tête 1 fois sur 80 ; le même fichier, l'un des plus reliés
du dépôt, venait en tête sur 57 questions). Ce n'est pas ce que graphify cherche à faire : il n'est donc pas
dans les tableaux, à côté des autres outils.

Temps d'une recherche : 0,3 s avec `--vite`, environ 6 s avec le reclasseur (20 passages renotés,
comme pour les notes). Le regroupement des petits morceaux a été choisi après avoir passé le jeu 2 (il faisait
0,85 sans) : ce jeu n'est donc plus tout à fait neutre. Ces chiffres viennent d'un seul dépôt.

**Avec un agent.** Le même dépôt, 20 questions du jeu 2, un agent Claude Sonnet en session isolée
(`claude -p`) : d'un côté les outils de lecture et de recherche de Claude Code (Read, Grep, Glob),
de l'autre les mêmes plus `mem code`.

| | agent + grep | agent + `mem code` |
|---|---|---|
| bon fichier trouvé | 18/20 | 19/20 |
| appels d'outils (total ; médiane par question) | 62 ; 2,5 | 29 ; 1 |
| tours | 3,5 | 2 |
| jetons écrits par l'agent | 13,3 k | 8,2 k |
| coût des 20 sessions | 1,29 $ | 1,06 $ (−18 %) |
| durée médiane d'une session | 10 s | 14 s |

Dans 17 sessions sur 20, un seul `mem code` a suffi à répondre. Un agent qui sait chercher fait déjà
bien mieux que le `grep` mécanique du banc : le gain porte surtout sur les appels, les tours et les
jetons ; la justesse est à peu près la même (19/20 contre 18/20, une seule question d'écart). Chaque recherche reclassée coûte environ 6 s, d'où la durée un peu plus
longue. Petit essai : 20 questions, un modèle, un dépôt.
