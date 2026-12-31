# mem — chercher dans la mémoire de vos agents, et dans vos notes Markdown

*English: [README.md](README.md)*

`mem` retrouve ce que vos agents de code ont déjà noté, même quand la question n'emploie pas les mots de la note. Il
cherche de la même façon dans vos propres notes Markdown : un coffre **Obsidian**, un dossier **Logseq**, ou n'importe
quel dossier de fichiers `.md`. C'est un seul script Python, qui cherche sur votre machine et dit où chaque passage est
écrit (`note:ligne`).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/storyboard-court.fr.sombre.png">
  <img alt="Quatre dessins. grep ne voit que ses mots : il cherche « déployer » et rate la note qui dit « mise en production ». Deux chemins, un classement : mem cherche par les mots et par le sens, puis fusionne. Des passages, pas une réponse : chaque résultat dit sa note et sa ligne. /clear, puis la reprise : la conversation est vidée, l'agent relit son point et reprend." src="docs/storyboard-court.fr.png">
</picture>

- L'histoire de `mem` en entier, douze plans : [image](docs/storyboard.fr.png) ou [page web](https://drly77.github.io/mem-agents/storyboard.fr.html)
- L'équipe d'agents d'où il vient, seize diapositives : [PDF](docs/equipe.fr.pdf) ou [page web](https://drly77.github.io/mem-agents/equipe.fr.html)

## Essayer en deux minutes

Il faut git et Python 3.11 ou plus, rien d'autre. Le dépôt contient une petite mémoire d'exemple, celle d'une boutique
imaginaire :

```
git clone https://github.com/drly77/mem-agents && cd mem-agents
MEM_DIR=exemples/memoire ./mem chercher --vite "qui a le droit de déployer ?"
```

Parmi les réponses :

```
project/deploiement.md:8  [project] 2026-11-13  deploiement
    Seule la CI met en production : un humain ne lance jamais le script de déploiement à la main.
    La branche main est déployée chaque soir à 19 h, si la revue de code est approuvée et la suite verte.
```

Sans numpy ni Ollama, `mem` prévient et cherche par les mots seulement ; l'ordre des réponses peut alors changer.
L'index va dans `~/.local/share/mem/`, les notes ne sont pas touchées. Pour vos propres notes :
[Installation](#installation).

## Ce que `mem` fait, et ce qu'il ne fait pas

**Claude Code**, comme **OpenClaude**, garde une mémoire pour chaque projet. Ce sont des notes Markdown
rangées dans `~/.claude/projects/<projet>/memory/`, avec un index, `MEMORY.md`, que l'agent relit
à chaque session. Tant que les notes sont peu nombreuses, tout va bien. Passé quelques dizaines,
l'agent ne peut plus tout relire : il se rabat sur `grep`, et passe à côté de ce qui a été
écrit avec d'autres mots.

`mem` est un seul script Python qui cherche dans ces notes **en local** :

- **par mots** : SQLite FTS5 (BM25), accents ignorés, titres et descriptions pesés plus lourd ;
- **par le sens** (facultatif) : vecteurs bge-m3 calculés par un Ollama local ;
- **avec reclassement** (facultatif) : les 20 premiers passages sont renotés par
  Qwen3-Reranker-4B, que `llama-server` (llama.cpp) garde chargé et qui les note 10 à la fois,
  sans aucun appel réseau ; quand le système le permet, il tourne en plus enfermé sans réseau
  (`unshare -rn`, voir [Installation](#installation)).

### Avec quel agent

| Agent | Les notes qu'il écrit lui-même | Ce qu'il faut faire |
|---|---|---|
| **Claude Code**, **OpenClaude** | Markdown, un dossier par projet | rien : `mem` trouve celui du projet |
| **Codex**, sa mémoire activée | Markdown, un dossier commun à tous les projets | déclarer ce dossier : [la mémoire de Codex](docs/dossiers-documents.fr.md#la-mémoire-de-codex) |
| **OpenCode** | sa documentation n'en décrit pas | rien à chercher de ce côté ; il peut lancer `mem` sur vos autres notes |

Tout agent qui lance des commandes peut se servir de `mem`, si vous le lui dites dans ses consignes : `CLAUDE.md` pour
Claude Code, `AGENTS.md` pour Codex et OpenCode. `mem retrouver`, lui, ne lit que les conversations de Claude Code.

### Pas seulement la mémoire des agents

Vos notes personnelles ou celles de l'équipe se cherchent avec la même commande, par vous comme par vos agents :

```
# ce dossier seul
mem --dossier ~/Obsidian/MonCoffre chercher "plan de reprise"

# déclarer le dossier, une fois
mkdir -p ~/.config/mem
echo ~/Obsidian/MonCoffre >> ~/.config/mem/dossiers

# depuis un projet : sa mémoire, puis vos dossiers
mem chercher --tous "plan de reprise"
```

Il n'y a rien à installer dans Obsidian : `mem` lit les fichiers `.md`, et une recherche n'en modifie aucun. Une
application qui range ses notes dans sa propre base (Notion, Joplin…) doit d'abord les exporter en Markdown. Dossiers à
exclure, liens `[[note]]`, dossiers suivis par git, PDF et Word :
[Vos autres dossiers et vos documents](docs/dossiers-documents.fr.md).

### Ce qu'il garantit, et ses limites

Les notes restent la seule source : `mem` n'en tient qu'un index, refait dès qu'une note change.
Aucun texte ne quitte la machine ; seule exception, `mem synthese`, qui demande un outil à part, non fourni.

Ce qu'il ne fait pas :

- **Il ne rédige pas de réponse.** Il rend des passages classés ; l'agent les lit, ouvre la note et la cite
  ([la différence avec une chaîne RAG](docs/commandes.fr.md#des-passages-pas-une-réponse)).
- **Il n'ajoute rien à l'invite dans le dos de l'agent.** C'est une commande que l'agent lance, comme `grep`. Les hooks
  fournis sont facultatifs et n'ajoutent que de courts avis.
- **Il ne dit pas si une note est encore vraie.** Un passage est un indice daté, à vérifier en direct ; `mem perimes`
  ne repère que les renvois morts et les notes remplacées, archivées ou que rien ne cite.

## Les commandes

Chaque commande a aussi un nom anglais (`mem search`, `mem show`…). Toutes les options :
[docs/commandes.fr.md](docs/commandes.fr.md).

| Commande | Ce qu'elle fait |
|---|---|
| **Chercher** | |
| `mem chercher "qui a le droit de déployer ?"` | dans les notes, par les mots et par le sens |
| `mem chercher --vite "…"` | sans reclassement : ~0,3 s |
| `mem chercher "sauvegarde la semaine dernière"` | une date dans la question fait remonter ce qui a été écrit à ce moment-là |
| `mem chercher --tous "…"` | la mémoire du projet, puis [vos autres dossiers](docs/dossiers-documents.fr.md) : coffre Obsidian, PDF, Word… |
| `mem retrouver "pourquoi l'ancien relais ?"` | dans [les anciennes conversations](docs/retrouver.fr.md) de Claude Code |
| `mem code "où est géré l'envoi programmé"` | dans [le code du dépôt courant](docs/code.fr.md) |
| **Lire et relier** | |
| `mem voir project/deploiement.md:12` | un passage dans son contexte, et les notes liées |
| `mem liens project/deploiement.md` | ce que la note cite, et ce qui la cite |
| `mem graphe "déploiement"` | une [page locale à explorer](docs/commandes.fr.md#voir-les-liens--mem-graphe) : les notes trouvées et leurs liens |
| `mem voisins project/x.md` | les notes qui disent déjà la même chose |
| **Écrire et reprendre** | |
| `mem ajouter --type feedback "titre" < texte` | une note de plus ; refusée si elle ressemble à un secret ou redit une note existante |
| `mem point point.md` | un point de reprise neuf avant /clear, l'ancien archivé mot pour mot |
| `mem verifier-perte AVANT APRES` | rien de perdu entre deux copies d'un dossier de notes |
| **Entretenir et mesurer** | |
| `mem etat` | notes, passages, lignes écartées comme secrets |
| `mem perimes` | renvois morts ou vers une note remplacée, notes que rien ne cite |
| `mem doublons` | notes qui se répètent ou se contredisent |
| `mem bench questions.tsv` | la qualité des réponses sur vos propres questions |
| `mem selftest` | l'autotest, dans une mémoire jetable |

## Comment ça marche

```mermaid
flowchart LR
  Q["question<br/>mem chercher"] --> W["index des mots<br/>SQLite FTS5, BM25"]
  Q --> S["index du sens<br/>bge-m3, Ollama local"]
  W --> F["fusion des deux classements<br/>RRF"]
  S --> F
  F --> R["reclassement des 20 premiers<br/>Qwen3-Reranker-4B, llama-server<br/>service mem-reclasseur, socket Unix"]
  R --> A["passages classés<br/>note:ligne"]
  N[("notes .md<br/>seule source de vérité")] -. "réindexées si elles changent" .-> W
  N -.-> S
```

- Les notes ne sont jamais modifiées par une recherche : `mem` tient à côté un index
  (`~/.local/share/mem/<projet>.db`), refait pour les seules notes qui ont changé.
- Le sens et le reclassement sont facultatifs : sans Ollama, la recherche s'arrête aux mots ;
  `--vite` s'arrête après la fusion (~0,3 s au lieu de ~11 s).
- Tout reste sur la machine : Ollama en local, et le reclasseur ne fait aucun appel réseau.

## Installation

1. **Le script** (Python 3.11 ou plus, testé avec 3.11 et 3.12 ; numpy pour la recherche par le sens) :
   ```
   install -m 755 mem ~/.local/bin/mem
   mem selftest
   ```
   Lancé depuis un dossier de projet (ou un de ses sous-dossiers, worktrees compris), `mem` trouve
   la mémoire Claude Code de ce projet. Ailleurs : `--dossier` ou `MEM_DIR`. Il n'ouvre jamais par
   défaut la mémoire d'un autre projet.
   `mem --dossier ~/code/autre-projet chercher "…"` cherche dans la mémoire de ce projet depuis
   n'importe où (`--dossier ~/code/autre-projet code "…"` cherche dans son code) ; une ligne sur
   stderr indique la mémoire utilisée. Un dépôt git sans mémoire Claude Code est refusé au lieu
   d'être indexé.

2. **La recherche par le sens** (facultatif) : [Ollama](https://ollama.com) en local, puis
   `ollama pull bge-m3`. Sans Ollama, `mem` cherche par mots seulement, sans erreur.

3. **Le reclassement** (facultatif) :
   ```
   cd reclasseur && ./installer.sh --service
   ```
   Le script télécharge `llama-server` (llama.cpp b12128, archive officielle pour Linux x86_64 avec
   Vulkan) et le modèle Qwen3-Reranker-4B Q4_0 depuis Hugging Face (2,4 Go), vérifie leurs empreintes
   SHA-256, fait un essai, puis, avec `--service`, active une unité systemd utilisateur qui garde le
   modèle chargé et répond sur un socket Unix réservé à l'utilisateur. Sans carte graphique : `--cpu`.
   Avec une autre version de llama.cpp (CUDA, ROCm, ARM…) : `--llama-server CHEMIN`. L'installateur est écrit pour Linux.
   Si le service est arrêté, `mem` classe par mots et sens seulement, et le signale.

   Sur certains systèmes (par exemple Ubuntu 24.04), les espaces de noms non privilégiés sont bloqués :
   `unshare -rn` échoue, et l'installateur écrit alors l'unité sans lui. Le reclasseur ne fait de toute
   façon aucun appel réseau ; `unshare` n'est qu'une seconde barrière.

   L'ancienne méthode, par Node.js et node-llama-cpp (`installer-node.sh`), marche encore, environ deux
   fois plus lente : le modèle y note les passages un par un.

## Avec Claude Code

Un outil de recherche ne sert que si l'agent pense à s'en servir, et une mémoire que si elle survit à la fin de la
conversation. Le dossier `integration/` contient de quoi faire les deux :

1. **Dire à l'agent quand chercher** : quelques lignes à ajouter à votre CLAUDE.md.
2. **Avant un /clear ou un /compact** : `/avant-clear`, et l'agent écrit où il en est ; `mem point` archive l'ancien
   point mot pour mot.
3. **Taper /clear** (ou /compact).
4. **Au redémarrage** : un hook demande à l'agent de relire son point et de reprendre.

La marche à suivre complète, et la façon d'alléger CLAUDE.md et MEMORY.md sans rien perdre, sont dans
[docs/claude-code.fr.md](docs/claude-code.fr.md). Le gain en jetons vient surtout de cet allègement et d'un plafond de
contexte, pas de `mem` : [docs/contexte.fr.md](docs/contexte.fr.md) le détaille.

## Résultats

Sur une vraie mémoire de 208 notes en français, avec 200 questions écrites par un autre agent, les 1er et
2 décembre 2026 :

| | Bonne note en tête | MRR | Durée d'une recherche |
|---|---|---|---|
| mots et sens (`--vite`) | 112 sur 200 | 0,65 | ~0,3 s |
| avec le reclassement | 144 sur 200 | 0,78 | ~7 s |
| avec le reclassement et les puces voisines regroupées (version actuelle) | 154 sur 200 | 0,82 | ~11 s |

MRR : moyenne de 1/rang de la bonne note (1 = toujours en tête). Les durées sont celles d'un portable à carte graphique
intégrée ; sans carte graphique, le reclassement est trop lent, restez avec `--vite`. C'est un seul corpus, privé, et les
réglages ont été choisis dessus : essayez sur vos propres questions avec `mem bench`. Le détail, et la comparaison avec
basic-memory, qmd, Hindsight et memtomem : [docs/mesures.fr.md](docs/mesures.fr.md).

## Secrets

Une ligne qui ressemble à un secret (clé privée, jeton connu, `password: …`, URL à identifiants,
longue suite aléatoire…) n'entre pas dans l'index : sa valeur devient `[masqué]`, ou la ligne est
retirée, et `mem etat` la compte. Ce masquage repose sur des formes reconnaissables et **en laisse passer** : un mot de passe écrit en
minuscules dans une phrase (« le mot de passe est hunter ») ne se distingue pas de « le mot de passe
est requis » et reste visible. Le plus sûr reste de ne jamais écrire de secret dans la mémoire.

Les valeurs affectées en Python sont masquées aussi, avec un type ou un préfixe, jusqu'au guillemet fermant :
`api_key: str = "…"`, `password = b"…"`. Les versions d'avant le 31 décembre 2026 les laissaient passer :
si vous en mettez une à jour, voir [CHANGELOG.md](CHANGELOG.md).

## D'où vient `mem`

Je travaille tous les jours avec un **système multi-agents** : plusieurs sessions Claude Code,
chacune avec son rôle (coordination, développement, relecture, exploitation), qui s'échangent des
messages, se passent le travail et partagent la même mémoire de projet. `mem` est né de cette
expérience. La mémoire commune qui grossit, le contexte relu à chaque échange, les décisions
oubliées après un /clear : je les ai rencontrés avant de chercher à les régler, et les chiffres de
cette documentation ont été mesurés sur cette installation.

Le code et la documentation ont été écrits avec ces agents. Je décide de ce qu'il faut faire, je
valide les changements et je fais refaire les mesures ; les agents écrivent le code et les textes,
se relisent entre eux et lancent les tests.

[![Une diapositive de la présentation : l'humain donne le go, un coordinateur, des développeurs, un relecteur et des exploitants, autour d'une mémoire commune](docs/equipe.fr.png)](docs/equipe.fr.pdf)

*La présentation : [seize diapositives en PDF](docs/equipe.fr.pdf), ou [en page web, avec les commentaires](https://drly77.github.io/mem-agents/equipe.fr.html).*

## Documentation

| Page | Ce qu'on y trouve |
|---|---|
| [Les commandes](docs/commandes.fr.md) | toutes les options, `mem graphe`, la différence avec une chaîne RAG |
| [Avec Claude Code](docs/claude-code.fr.md) | /clear, /compact, point de reprise, démarrage allégé |
| [Vos autres dossiers et vos documents](docs/dossiers-documents.fr.md) | Obsidian, PDF, Word, PowerPoint, Excel |
| [Retrouver un échange passé](docs/retrouver.fr.md) | `mem retrouver` |
| [Chercher dans le code](docs/code.fr.md) | `mem code`, ses mesures, l'essai avec un agent |
| [Mesures](docs/mesures.fr.md) | durée, qualité, outils libres |
| [Pourquoi cet outil](docs/contexte.fr.md) | ce que coûte le contexte, et ce que nous avons réduit |
| [Réglages](docs/reglages.fr.md) | variables, synonymes, dates, conventions |

## Contenu du dépôt

- `mem` : le script, seul fichier indispensable ;
- `integration/doc-md` : le convertisseur de documents en bac à sable (markitdown), facultatif ;
- `reclasseur/` : l'installateur du reclasseur (llama-server), et l'ancienne méthode par Node.js ;
- `systemd/` : l'unité utilisateur du reclasseur (et celle de l'ancienne méthode) ;
- `integration/` : de quoi brancher `mem` sur Claude Code (extraits de CLAUDE.md et de settings.json,
  hooks, procédure avant /clear, allègement du démarrage) ;
- `exemples/` : une petite mémoire d'exemple et un banc de questions au format de `mem bench` ;
- `docs/` : la documentation détaillée, le storyboard et la présentation, en français et en anglais ;
- `CHANGELOG.md` : les changements qui vous demandent quelque chose.

## Licences

`mem` : MIT (voir [LICENSE](LICENSE)). Téléchargés à l'installation et jamais fournis ici :
[llama.cpp](https://github.com/ggml-org/llama.cpp) (MIT, ggml-org) ; les modèles bge-m3 (MIT, BAAI), Qwen3-Reranker-4B (Apache 2.0, Qwen) dans sa conversion GGUF de
[giladgd](https://huggingface.co/giladgd/Qwen3-Reranker-4B-GGUF).

Fournies dans `docs/fonts/`, pour les pages et les images de la documentation : Geist, Geist Mono et Kalam, sous
[SIL Open Font License 1.1](docs/fonts/README.md).
