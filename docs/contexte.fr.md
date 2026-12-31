# Pourquoi cet outil : le coût du contexte

*English: [context.en.md](context.en.md) · [retour au README](../README.fr.md)*

`mem` est né d'un problème de coût autant que de recherche. Dans Claude Code, **chaque échange
relit tout le contexte** : les fichiers chargés au démarrage (CLAUDE.md, MEMORY.md) et toute la
conversation. Plus le contexte est gros, plus chaque tour coûte cher, en argent ou en quota.

Le contexte, c'est tout ce que le modèle relit avant de répondre, à chaque tour :

1. **Claude Code lui-même** : ses instructions et la description de ses outils, environ 40 000 tokens
   chez nous (selon la version et les outils activés), présents dès le premier tour ;
2. **les fichiers de démarrage** : CLAUDE.md (global et du projet) et MEMORY.md ;
3. **la conversation** : vos messages, les réponses, les fichiers lus, les sorties de commandes. Elle
   grossit à chaque tour, et c'est elle qui finit par peser le plus.

Grâce au cache des prompts, cette relecture coûte moins cher, mais elle se paie quand même, et
d'autant plus que le contexte est gros.

Chez nous, après des semaines de travail à plusieurs agents, trois choses avaient pris trop de place :

- **CLAUDE.md** : 23 Ko de règles, relus à chaque démarrage et après chaque compact ;
- **MEMORY.md** : 111 lignes, 24 Ko, chargées de même dans chaque session ;
- **les conversations** : la fenêtre de 1 million de tokens permettait de pousser une session
  jusqu'à 500 000 tokens avant de la compacter, et chaque tour relisait alors un demi-million de tokens.

Ce que nous avons fait :

1. **Un plafond de contexte à 250 000 tokens** au lieu de la moitié de la fenêtre de 1 million
   (500 000) : au-delà, l'agent écrit son point de reprise et la session est vidée (/clear) ou
   compactée. Le tour le plus cher coûte alors deux fois moins qu'avant : 250 000 tokens relus au
   lieu de 500 000. Ce plafond est tenu chez nous
   par un hook `Stop` qui n'est pas fourni ici (voir la fin de [Avec Claude Code](claude-code.fr.md)).
   250 000 est le meilleur compromis **pour notre usage** : assez de place pour une tâche longue
   (lecture de code, tests, relectures) sans vider la session au milieu, assez peu pour que chaque
   tour reste raisonnable. Ce seuil dépend du travail : avec des tâches courtes, un seuil
   plus bas économise davantage ; avec de très gros fichiers à garder sous les yeux, il en faut
   plus. À adapter à votre besoin, en regardant ce que coûtent vos sessions.
2. **Des fichiers chargés au démarrage réduits à l'essentiel** : CLAUDE.md passé de 23 Ko à 4 Ko
   (l'ancienne version complète archivée), MEMORY.md de 111 à 43 lignes (24 Ko à 8 Ko), les
   anciennes entrées déplacées mot pour mot dans `archive/`, sans rien perdre (contrôlé par
   `mem verifier-perte`). Ces deux fichiers pèsent 74 % de moins (47 Ko → 12 Ko, de l'ordre de
   15 000 → 4 000 tokens). Claude Code compris, le démarrage passe d'environ 55 000 à 44 000 tokens,
   et ces ~11 000 tokens sont rendus à la conversation : sous le même plafond, l'agent garde plus de
   messages, de code lu et de résultats en vue avant de devoir passer par /clear.
   Pour faire de même sur votre projet : `/alleger-demarrage` (voir [Avec Claude Code](claude-code.fr.md)).
3. **`mem` pour retrouver le reste à la demande** : ce qui n'est plus chargé d'office reste
   dans les notes, et l'agent le cherche quand il en a besoin, au lieu de tout garder en contexte.
   Une recherche coûte quelques secondes et quelques centaines de tokens de résultats ; garder
   ces notes en contexte coûtait leur taille entière à chaque tour.

**D'où viennent les économies.** L'essentiel des gains de tokens annoncés vient des deux premières
mesures : alléger CLAUDE.md et MEMORY.md, et plafonner le contexte à 250 k tokens. Ce sont de bonnes
pratiques que vous pouvez appliquer sans installer `mem`. L'outil sert surtout à ne pas perdre
l'accès à ce qu'on sort du démarrage.

![Avant et après : au pire 500 k puis 250 k tokens relus à chaque tour ; fichiers de démarrage 47 Ko → 12 Ko (−74 %) ; sous le plafond de 250 k, ~11 k tokens rendus à la conversation](contexte.fr.svg)

Les seuils sont des réglages, donc exacts : compactage vers 500 000 tokens avant, plafond de 250 000 après. Les chiffres
du démarrage sont des ordres de grandeur, mesurés au premier tour de nos sessions (champ `usage` des
transcriptions de Claude Code) : 46 000 à 60 000 tokens sur 3 sessions d'avant, 37 000 à 45 000 sur
11 sessions d'après. La part de CLAUDE.md et MEMORY.md est estimée d'après leur taille, le reste revient
à Claude Code, dont la part varie avec sa version et les outils activés (nous avions aussi coupé des
connecteurs inutilisés). Au pire, un tour relisait ~500 000 tokens ; il en relit au plus ~250 000.

Sans point de reprise, un /clear ferait tout oublier à l'agent. Avec `mem point`, il note où il en
est juste avant ; une fois la conversation vidée, il relit cette note et va chercher le reste avec
`mem`.
