# Réglages, synonymes, dates et conventions

*English: [settings.en.md](settings.en.md) · [retour au README](../README.fr.md)*

## Réglages

| Variable | Rôle |
|---|---|
| `MEM_DIR` | dossier mémoire |
| `MEM_LANG` | `fr` ou `en` : langue de l'aide et des messages (défaut : d'après `LC_ALL`, `LC_MESSAGES`, `LANG` ; anglais) |
| `MEM_DATES_US` | `1` : « 11/12 » se lit mois/jour (12 novembre), dans les questions et en tête des passages (défaut : jour/mois) |
| `MEM_DOCS=0` | sans documents (PDF, Word…) dans l'index |
| `MEM_CONVERTISSEUR` | convertisseur des documents (sinon `doc-md` du PATH, ou `~/.local/bin/doc-md`) |
| `MEM_DATES_GIT=0` | dater les passages sans date par la dernière écriture de la note, au lieu du commit git qui a écrit leur ligne la plus récente |
| `MEM_POIDS_PERIODE` | poids du classement « dans la période » quand la question contient une date (1.5) |
| `MEM_DB` | base de l'index (sinon `~/.local/share/mem/<projet>.db`, 0600) |
| `MEM_INDEX=existant` | chercher dans l'index tel qu'il est, sans le mettre à jour même si une note a changé (pour un hook qui a peu de temps) ; si cette mémoire n'a pas encore d'index, il est construit |
| `MEM_SENS=0` | sans recherche par le sens |
| `MEM_SENS_URL` | adresse d'Ollama (`http://127.0.0.1:11434/api/embed`) |
| `MEM_SENS_GARDER=0` | laisser Ollama décharger bge-m3 au bout de 5 minutes |
| `MEM_RECLASSER=0` | sans reclassement (comme `--vite`) |
| `MEM_RECLASSEUR` | dossier du reclasseur |
| `MEM_SYNONYMES` | groupes de synonymes en plus (sinon `$XDG_CONFIG_HOME/mem/synonymes.txt`, ou `~/.config/…`) |
| `MEM_RECLASSEUR_SOCKET` | socket du service de reclassement (sinon `$XDG_RUNTIME_DIR/mem-reclasseur.sock` ; jamais `/tmp`) |
| `MEM_PROJETS` | racines des mémoires par projet, séparées par « : » (sinon `~/.claude/projects` puis `~/.openclaude/projects`) |
| `MEM_POINT_NOTE`, `MEM_POINT_ARCHIVE` | note du point de reprise et son archive (`project/point-de-reprise.md`, `archive/point-de-reprise.md`) |
| `AGENT_NOM` | nom de l'agent : `mem ajouter` le note comme auteur, et `mem chercher` ne montre que ses notes et celles sans auteur (`--tous` pour toutes) |
| `MEM_RETROUVER_DB` | base de `mem retrouver` (sinon `~/.local/share/mem/conversations.db`) |
| `MEM_RETROUVER_SOURCE` | dossier des transcriptions (sinon `~/.claude/projects`) |
| `MEM_RETROUVER_POIDS_SENS` | poids du sens dans la fusion de `mem retrouver` (0.5) |
| `MEM_UTILISATEUR` | nom affiché pour vos messages (sinon `~/.config/mem/utilisateur`, ou « user ») |
| `MEM_CODE_DB` | base de `mem code` (sinon `~/.local/share/mem/<dépôt>.code.db`) |
| `MEM_CODE_EXT` | extensions lues par `mem code`, séparées par des virgules (`.py,.yaml,.yml,.sh,.js,.ts,.toml,.html`) |
| `MEM_CODE_REGROUPE` | taille visée des passages regroupés de `mem code`, en caractères (1500 ; 0 : jamais regroupés) |

## Synonymes, dates et conventions

Synonymes propres à un projet : un groupe par ligne, mots séparés par des virgules.
```
relecteur, relecture, revue-de-code
conteneur, vm, proxmox
```

Les dates et les mots outils sont compris en français et en anglais (« 12/11 », « 12 novembre »,
November 12, two days ago…) ; les synonymes intégrés sont seulement français.

Une question qui demande le « dernier », l'« actuel » ou le « récent » n'est ni cherchée par le sens ni reclassée :
la date y compte plus que la proximité de sens, et `mem` met alors les passages les plus récents en tête.

Conventions reconnues : l'en-tête YAML des notes Claude Code (`name`, `description`, `metadata.type`),
les dates en tête d'entrée (`- 08/11 …`, `## 2026-11-08`), et les notes de reprise (« POINT DE
REPRISE ») traitées comme un journal : leurs vieux passages passent derrière les règles, sauf si la
question demande le « dernier » état.

Le fichier que l'agent charge déjà à chaque session reste hors de la recherche par défaut : `MEMORY.md` à la racine de la
mémoire, ou `memory_summary.md` s'il y en a un (Codex). Une note que son en-tête classe `type: index` aussi : `mem etat` la
signale, et `mem chercher` quand il ne trouve rien. `mem bench` rend le code 3 si une question attend une telle note, car
le score est alors faux, et le code 2 si une note attendue n'existe pas.

Les paroles d'une vidéo gardées dans une note, une phrase minutée par ligne (`> 12:34 texte`), sont découpées en
passages d'environ 1 200 caractères, toujours au début d'une ligne minutée.
