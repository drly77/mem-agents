# Avec Claude Code : la mémoire, /compact et /clear

*English: [claude-code.en.md](claude-code.en.md) · [retour au README](../README.fr.md)*

Un outil de recherche ne sert que si l'agent pense à s'en servir, et la mémoire n'est utile que si
elle survit à la fin de la conversation. Claude Code offre deux façons de la vider :

- **/compact** remplace la conversation par un résumé écrit par le modèle. La session continue, mais
  le résumé perd des détails (identifiants de commits, chemins, raisons d'une décision).
- **/clear** repart d'une conversation vide. Il ne reste que les fichiers : CLAUDE.md, MEMORY.md et
  les notes. C'est plus économique (chaque échange relit tout le contexte, qui repart presque
  vide), et rien ne dépend d'un résumé qui perd des détails, à condition que l'agent ait écrit
  avant ce qu'il doit savoir.

Le cycle proposé, avec les fichiers du dossier `integration/` :

1. **Dire à l'agent quand chercher** : ajouter `integration/CLAUDE.md.extrait` à votre CLAUDE.md
   (global `~/.claude/CLAUDE.md` ou celui du projet).
2. **Avant un /clear ou un /compact** : copier `integration/avant-clear.md` dans `~/.claude/commands/`,
   puis taper `/avant-clear`. L'agent écrit un point de reprise (état vérifié, travaux en cours,
   décisions, prochaine étape, « À FAIRE EN PREMIER ») et le range avec `mem point` :
   l'ancien point part **mot pour mot** dans `archive/point-de-reprise.md`, un contrôle vérifie
   qu'aucune ligne n'a disparu (sinon rien n'est écrit), et le dossier mémoire est commité s'il est
   un dépôt git (au nom de `--auteur` si git n'a pas d'identité ; un commit raté est signalé).
3. **Taper /clear** (ou /compact).
4. **Au redémarrage, le hook relance l'agent** : installer `integration/mem-reprise` dans le PATH
   (`install -m 755 integration/mem-reprise ~/.local/bin/`) et ajouter le contenu de
   `integration/settings.json.extrait` à `~/.claude/settings.json`. À chaque session qui démarre
   après un /clear ou un /compact, son texte est ajouté au contexte : l'agent relit son point,
   fait sa section « À FAIRE EN PREMIER », et cherche avec `mem` avant d'affirmer un état passé.

**Alléger CLAUDE.md et MEMORY.md (une fois, puis de temps en temps).** Ces deux fichiers sont relus à
chaque échange ; tout le reste peut attendre dans des notes que `mem` retrouve à la demande. Copier
`integration/alleger-demarrage.md` dans `~/.claude/commands/`, puis taper `/alleger-demarrage` : l'agent
archive chaque CLAUDE.md mot pour mot, n'y garde que ce qui doit jouer à chaque échange (interdits et
règles de sécurité, réflexes qui déclenchent une recherche, environnement indispensable), déplace
l'historique, les incidents, les exemples et les procédures longues dans des notes, refait de MEMORY.md
un index (une ligne par règle durable, aucun état de chantier), vérifie avec `mem verifier-perte`
qu'aucune ligne n'est perdue, puis essaie trois recherches. Sans la commande, il suffit de demander à
votre agent : *« Allège CLAUDE.md et MEMORY.md en suivant integration/alleger-demarrage.md de mem :
archive d'abord, déplace sans réécrire, rien de perdu (mem verifier-perte), et montre-moi ce que tu as
gardé. »* Relisez son compte rendu avant de vous y fier.

```mermaid
flowchart LR
  T["l'agent travaille<br/>et cherche avec mem"] --> P["/avant-clear<br/>il écrit son point de reprise"]
  G["hook Stop, non fourni<br/>plafond de contexte"] -.-> P
  P --> MP["mem point<br/>ancien point archivé mot pour mot,<br/>contrôle, commit"]
  MP --> C["/clear ou /compact"]
  C --> H["hook SessionStart<br/>mem-reprise"]
  H --> L["l'agent relit son point<br/>et fait « à faire en premier »"]
  L --> T
```

`mem` reconnaît ces points (« POINT DE REPRISE ») : les plus anciens passent derrière les règles
durables, sauf si la question demande le « dernier » état. Plusieurs agents sur un même projet :
`mem point --note project/point-<agent>.md --archive archive/point-<agent>.md --auteur <agent>`,
ou `MEM_POINT_NOTE` et `MEM_POINT_ARCHIVE` dans l'environnement de chaque agent (le hook lit aussi
`MEM_POINT_NOTE`).

Nous ne le fournissons pas, mais un hook `Stop` peut aussi surveiller la taille du contexte. Passé un
seuil, il demande à l'agent de lancer `/avant-clear`, avant que la session ne coûte trop cher.
