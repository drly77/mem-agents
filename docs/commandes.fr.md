# Les commandes de `mem`

*English: [commands.en.md](commands.en.md) · [retour au README](../README.fr.md)*

## Toutes les commandes

Chaque commande et chaque option a aussi un nom anglais, qui marche de la même façon : `search`, `show`,
`add`, `status`, `duplicates`, `neighbors`, `stale`, `handover`, `check-loss`, `index`, `recall`, `links` ; `--dir`,
`--fast`, `--in`, `--all`, `--since`, `--anyway`, `--threshold`, `--depth`, `--repo`, `--author`. L'aide et les messages suivent la
langue du système (français si `LANG` commence par `fr`, anglais sinon) ; `MEM_LANG=fr` ou `MEM_LANG=en` l'impose.

- `mem chercher "qui a le droit de déployer ?"` : chercher dans les notes, par les mots et par le sens, puis reclasser
- `mem chercher --vite "migration base"` : sans reclassement : ~0,3 s
- `mem chercher --dans project/ "relais"` : seulement ce sous-dossier (ou une note : project/x.md)
- `mem chercher --json "relais" | jq -r .ref` : une ligne JSON par résultat, pour un script (aussi : retrouver, code)
- `mem chercher "sauvegarde la semaine dernière"` : une date dans la question (le 12/11, fin octobre, il y a 2 semaines, November 12, 3 weeks ago…) fait remonter ce qui a été écrit à ce moment-là
- `mem voir project/deploiement.md:12` : finit par « Liée à : … », les notes liées à celle-ci
- `mem liens project/deploiement.md` : notes qu'elle cite (`[[nom]]`, `[titre](x.md)`), notes qui la citent, sa ligne de l'index, remplacements ; `--niveaux 2` : les notes liées à celles-là (le classement de mem chercher ne change pas). Hook : après une retouche de note, l'agent voit les notes qui la citent (une fois par session)
- `mem graphe "déploiement"` : page HTML : les notes trouvées et celles qu'elles citent ou qui les citent, à cliquer, glisser, zoomer (`--niveaux 2`, `--ouvrir`, `--sortie` F) ; page locale sans réseau, avec chemins et descriptions : ne pas la publier telle quelle
- `mem ajouter --type feedback "titre" < texte` : une note de plus ; refusée si elle ressemble à un secret ou redit une note existante (`--quand-meme` l'écrit malgré tout)
- `mem etat` : notes, passages, lignes écartées comme secrets
- `mem doublons` : notes qui se répètent ou se contredisent (par le sens), avec la date de chaque passage. Une note plus récente peut dire « remplace: nom-du-fichier-ancien » (sans .md, ou project/x) en tête : mem chercher montre alors l'ancienne après elle, marquée « remplacée par … ». Dans un dépôt git, un passage sans date prend celle du commit qui a écrit sa ligne la plus récente (`MEM_DATES_GIT=0` : date du fichier)
- `mem voisins project/x.md` : notes qui disent déjà ce que dit x.md (hook : `integration/mem-voisins-hook.py`)
- `mem perimes` : renvois morts : chemin, fichier, commit, note de l'index ; et renvois vers une note remplacée (remplace:) ou rangée dans archive/ ; et notes que rien ne cite (ni une autre note, ni l'index) ; une empreinte de fichier ou un commit accompagné d'un fichier ou d'un dépôt nommé sur la même ligne y est vérifié, et n'est signalé que s'il n'y correspond pas
- `mem bench questions.tsv` : top 1, top 3, MRR sur vos propres questions
- `mem retrouver "pourquoi l'ancien relais ?"` : échanges passés (transcriptions de Claude Code), voir [retrouver.fr.md](retrouver.fr.md)
- `mem retrouver --voir 1a2b3c4d:120` : ce message et ses voisins (sur une ligne sans message : le plus proche)
- `mem code "où est géré l'envoi programmé"` : dans le code du dépôt courant, voir [code.fr.md](code.fr.md)
- `mem point point.md` : point de reprise neuf avant /clear ou /compact
- `mem selftest` : l'autotest, dans une mémoire jetable
- `mem verifier-perte AVANT APRES` : contrôle que rien n'est perdu entre deux copies d'un dossier de notes
- `mem indexer` : refait l'index tout de suite (une recherche le met de toute façon à jour)

`mem COMMANDE --help` donne les options de chacune.

## Voir les liens : `mem graphe`

`mem graphe "déploiement" --ouvrir` ouvre dans le navigateur les notes trouvées, avec les notes qu'elles citent et
celles qui les citent. Un clic sur une note montre sa description et ses liens ; une note remplacée est reliée par
un trait en tirets.

![mem graphe sur une mémoire de démonstration : les notes trouvées pour « deploy », leurs liens et le panneau de la note choisie](graph.png)

*Mémoire de démonstration, aux notes inventées (en anglais). La page est un seul fichier local, qui ne charge
rien du réseau ; elle contient vos chemins et les descriptions de vos notes : ne la publiez pas telle quelle.*

## Des passages, pas une réponse

**`mem` s'arrête à la recherche.** Une chaîne RAG va chercher des passages, les colle d'elle-même dans
l'invite du modèle, et lui fait rédiger une réponse à partir d'eux. `mem` ne fait que la première
étape : c'est une commande que l'agent lance quand il en a besoin, au même titre que `grep`. Mais
`grep` ne trouve que ce qui correspond au motif qu'on lui donne, mots exacts ou expression régulière :
un passage qui dit la même chose avec d'autres mots lui échappe, à moins d'avoir prévu ces mots dans
le motif ; `mem` peut le trouver par le sens. Il
rend des passages classés du plus pertinent au moins pertinent, avec leur emplacement
(`note:ligne`) ; aucun modèle ne rédige de réponse, et rien n'est ajouté à l'invite dans le dos de l'agent. L'agent lit les passages, ouvre la note au
besoin, et la cite. Le reclassement ne fait que réordonner les résultats, il ne génère aucun texte.
Les hooks fournis, tous facultatifs (voir [Avec Claude Code](claude-code.fr.md)), n'ajoutent que de courts avis au contexte : les noms des notes
voisines après l'écriture d'une note, et, après un /clear, le rappel de relire le point de reprise.

**Notes et conversations.** `mem` donne à un agent une mémoire durable et
vérifiable : règles, décisions, état d'un chantier, point de reprise avant /clear. Ce qui compte est
écrit dans une note qu'une personne peut relire, corriger et committer, et chaque réponse renvoie à
`note:ligne`. Pour une chose seulement dite dans une ancienne conversation, jamais écrite (la
raison d'une décision, les mots exacts de l'utilisateur), `mem retrouver` cherche à part dans les
transcriptions de Claude Code (voir [Retrouver un échange passé](retrouver.fr.md)) : les notes restent la mémoire de travail, les
transcriptions un historique qu'on consulte.

## Une réponse rédigée : `mem synthese`

`mem synthese "…"` passe la main à un outil à part, `mem-synthese`, qui n'est **pas fourni** ici ; s'il n'est pas
installé, la commande le dit et s'arrête. C'est la seule commande qui appelle un modèle distant : la question part
sans filtre, avec des extraits des notes trouvées. Toutes les autres restent sur la machine.
