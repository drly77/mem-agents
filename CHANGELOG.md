# Changes / Changements

`mem` has no version numbers: the script on `main` is the current one. Only changes that ask something of you are
listed here; for the rest, see the [commit history](https://github.com/drly77/mem-agents/commits/main).

*`mem` n'a pas de numéro de version : le script de la branche `main` est le bon. Ne figurent ici que les changements
qui vous demandent quelque chose ; pour le reste, voir l'[historique](https://github.com/drly77/mem-agents/commits/main).*

## 2026-12-31

Notes at the root of a folder are now searched, even without `type:` in their header; they used to be left out. To keep
one out, add `type: index` to its header. `MEMORY.md` stays out, except in a Codex memory, where `memory_summary.md`
takes its place.

Python values assigned with a type or a prefix (`api_key: str = "…"`, `password = b"…"`) are now masked like the
others.

**If you update from an older version:** your notes and converted documents are filtered again on the next
search, but the `mem recall` database keeps the lines it already holds as they are. To filter them again, delete
`~/.local/share/mem/conversations.db` (and its `-wal` and `-shm` files), then run `mem recall`. Conversations
whose transcripts are no longer on disk will be missing from the new database.

### En français

Les notes posées à la racine d'un dossier se cherchent maintenant, même sans `type:` dans leur en-tête ; elles étaient
écartées. Pour en garder une à part, ajoutez `type: index` à son en-tête. `MEMORY.md` reste à part, sauf dans une mémoire de
Codex, où `memory_summary.md` prend sa place.

Les valeurs affectées en Python avec un type ou un préfixe (`api_key: str = "…"`, `password = b"…"`) sont maintenant
masquées comme les autres.

**Si vous mettez à jour une version plus ancienne :** vos notes et vos documents convertis sont filtrés de nouveau à la
prochaine recherche, mais la base de `mem retrouver` garde telles quelles les lignes qu'elle contient déjà. Pour
les filtrer de nouveau, effacez `~/.local/share/mem/conversations.db` (et ses fichiers `-wal` et `-shm`), puis
lancez `mem retrouver`. Les conversations dont la transcription n'est plus sur le disque manqueront dans la
nouvelle base.
