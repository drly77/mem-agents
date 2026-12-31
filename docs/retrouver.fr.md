# Retrouver un échange passé : `mem retrouver`

*English: [recall.en.md](recall.en.md) · [retour au README](../README.fr.md)*

```
mem retrouver "pourquoi la sauvegarde ne part pas du serveur"
mem retrouver --qui alice --depuis 2026-10-01 "VM 112"      # seulement les messages d'alice (votre nom d'utilisateur)
mem retrouver --voir 1a2b3c4d:120                        # le message et ses voisins
mem retrouver --indexer                                     # tout indexer d'un coup (le sens est long la 1re fois)
mem retrouver --etat
```

Il lit les transcriptions de Claude Code (`~/.claude/projects/<projet>/<session>.jsonl`) et n'en
garde que les échanges : les messages de l'utilisateur (tapés ou collés), ceux des autres sessions
(messages entre agents) et le texte des réponses. Les sorties d'outils, les rappels système, les
résumés de compaction, les contenus de skills et les sous-agents restent dehors. Chaque ligne passe
par le même filtre de secrets que les notes. Les fichiers sont lus au fil de l'eau (seulement ce qui
s'est ajouté) ; une recherche calcule au passage les vecteurs d'au plus 300 nouveaux passages, `--indexer` (par
exemple toutes les heures dans une minuterie) fait le reste.

Classement : mots (BM25) et sens (bge-m3) fusionnés ; le sens compte pour moitié des mots (pour les notes, autant). Mesuré
sur trois petits bancs de vraies questions (54 au total, MRR) : ce réglage et un sens 8 fois plus
lourd se valent en moyenne (0,71 et 0,69) ; le sens lourd gagne sur les questions reformulées, perd
sur les mots-clés, et perd sur le seul jeu tenu à l'écart du réglage (0,67 contre 0,78). Le
reclasseur n'y gagnait rien (`--reclasser` pour l'essayer quand même). Ces chiffres viennent d'une
seule installation.

Un résultat est un indice daté, jamais l'état actuel : ce qui a été dit a pu changer depuis.
L'index (`~/.local/share/mem/conversations.db`, 0600) contient vos conversations, secrets masqués
mais tout le reste en clair : ne le donnez jamais à un service ou un agent distant. Seul le format de
Claude Code est lu.

Deux fichiers facultatifs : `~/.config/mem/utilisateur` (le nom affiché pour vos messages, sinon « user ») et
`~/.config/mem/canaux` (préfixes de canal, un par ligne : « [Salon — Alice · 101500] texte » est
alors rangé sous « alice (Salon) »).
