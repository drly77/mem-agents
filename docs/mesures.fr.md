# Mesures : durée, qualité, comparaison

*English: [measurements.en.md](measurements.en.md) · [retour au README](../README.fr.md)*

## Ce que ça coûte, ce que ça rapporte

Nous avons fait les mesures sur un portable (Ryzen 7 8845HS, Radeon 780M intégrée, llama.cpp par
Vulkan), avec une vraie mémoire de 208 notes.

| Mode | Durée d'une recherche |
|---|---|
| `--vite` (mots + sens) | ~0,3 s |
| avec reclassement, service actif | ~11 s (~7 s avant le regroupement des puces, voir plus bas) |
| avec reclassement, processeur seul (`--cpu`) | ~17 à 22 s pour 10 passages ; 20 passages (non mesuré) devraient prendre environ le double, au-delà de la limite de 30 s : `mem` renonce alors et garde l'ordre mots + sens, donc **une recherche coûte 30 s de plus sans rien gagner**. Sans carte graphique, coupez le reclassement : `--vite` ou `MEM_RECLASSER=0` |
| ancienne méthode Node.js, service actif | ~6 à 8 s pour 10 passages ; 20 passages non mesuré, probablement ~12 à 16 s |

Qualité, sur un banc **privé** de 200 questions écrites par un autre agent à partir de cette mémoire
(paraphrases, situations, états passés). MRR : moyenne de 1/rang de la bonne note parmi les 10 premières
notes (1 = toujours en tête, 0 si elle n'y est pas). Mesuré les 1er et 2 décembre 2026.

| | banc de 200 | banc de 50 |
|---|---|---|
| mots + sens | MRR 0,65 (112/200 en tête) | MRR 0,65 (29/50 en tête) |
| mots + sens + reclassement | MRR 0,78 (144/200 en tête, 179/200 dans les 10 premières) | MRR 0,79 (37/50 en tête) |
| mots + sens + reclassement, puces regroupées | MRR 0,82 (154/200 en tête, 179/200 dans les 10 premières) | MRR 0,85 (41/50 en tête) |

Le sens pèse maintenant autant que les mots dans la fusion (il pesait moitié moins) : sur les questions
reformulées, les mots seuls enterraient la bonne note que le sens avait trouvée, et le reclasseur ne la
voyait jamais. Avec 20 passages renotés au lieu de 10, la bonne note arrive plus souvent jusqu'au
reclasseur. Les notes archivées restent derrière les notes à jour, sauf si la question est datée ou
les demande.

Les puces voisines d'une note forment maintenant un seul passage, jusqu'à 1 500 caractères ; une puce
datée en ouvre toujours un nouveau, pour garder sa date. Chaque passage porte plus de contexte : la bonne
note arrive plus souvent en tête, pour les questions directes comme pour les reformulées, au prix
d'environ 4 s de plus par recherche, surtout parce que le reclasseur lit des passages plus longs. Sans
sens ni reclassement, le gain est plus faible (MRR 0,53 → 0,56 sur le banc de 200). À l'affichage, un
passage long montre sa première ligne et les lignes qui contiennent les mots cherchés.

Ces chiffres portent sur un seul corpus, en français, d'un seul projet, et le reclasseur, le poids du
sens et le nombre de passages ont été choisis sur ces deux bancs. Avant de vous fier au reclassement, essayez-le sur vos
propres questions avec `mem bench` (format dans [exemples/questions.tsv](../exemples/questions.tsv)).

Ces mesures portent sur les notes. Celles des conversations sont dans [Retrouver un échange passé](retrouver.fr.md),
celles du code dans [Chercher dans le code](code.fr.md).

## Comparé à des outils libres

Pendant que `mem` prenait forme, nous l'avons mis face à des outils
libres, sur la même mémoire de notes **en français** et les mêmes questions. MRR : moyenne de 1/rang de
la bonne note dans les 10 premières notes trouvées (1 = toujours en tête), calculé de la même façon pour
les deux côtés, sauf face à basic-memory : `mem` y était jugé sur ses 10 premiers passages (deux au plus par note),
une règle un peu plus sévère pour lui. Le chiffre de `mem` est celui de sa version du jour de l'essai : il a progressé depuis
(voir plus haut).

| Outil | Mesure | À retenir |
|---|---|---|
| **basic-memory** 1.0.0 | MRR 0,41 au mieux, contre 0,69 pour `mem` le même jour (200 questions) | bonne note en tête 60 fois sur 200 ; modèle de sens par défaut (bge-small-en, **anglais**), non remplacé |
| **qmd** 2.9.0 | MRR 0,60 au mieux, contre 0,71 pour `mem` le même jour (200 questions) | écart surtout sur les **questions reformulées** (0,39 contre 0,59) ; sa recherche par mots (`qmd search`, question entière) exige tous les mots : 6 questions sur 200 en tête ; sa réécriture des questions (modèle par défaut) mêle de l'**anglais** au français dans environ une réécriture sur quatre et fait **baisser** le score (0,60 → 0,57) ; avec un modèle de sens multilingue (Qwen3-Embedding-0.6B), les modes essayés restent sous 0,60 |
| **Hindsight** | sur **20 questions** seulement : bonne note en tête 13 fois, contre 18 pour `mem` | il faut un **modèle de langue** pour apprendre les notes (2,6 millions de jetons pour 194 notes) ; modèle de sens par défaut **anglais seul**, remplacé pour l'essai par un modèle multilingue (multilingual-e5-small) |
| **memtomem** 0.7.12 | sur le code : **jeu égal** avec `mem code` une fois branché sur notre reclasseur | détail dans [Chercher dans le code](code.fr.md) |

Ce sont des mesures sur **notre usage**, sur un banc **privé** que vous ne pourrez pas rejouer, pas un
classement de ces outils : ils font aussi ce que `mem` ne fait pas (Hindsight rédige des synthèses,
par exemple). Pour comparer sur vos propres notes, écrivez vos questions et lancez `mem bench`.
