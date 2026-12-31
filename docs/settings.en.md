# Settings, synonyms, dates and conventions

*Français : [reglages.fr.md](reglages.fr.md) · [back to the README](../README.md)*

## Settings

| Variable | Purpose |
|---|---|
| `MEM_DIR` | memory directory |
| `MEM_LANG` | `en` or `fr`: language of help and messages (default: from `LC_ALL`, `LC_MESSAGES`, `LANG`; English) |
| `MEM_DATES_US` | `1`: « 11/12 » reads month/day (November 12), in questions and at the head of passages (default: day/month) |
| `MEM_DOCS=0` | no documents (PDF, Word…) in the index |
| `MEM_CONVERTISSEUR` | document converter (default: `doc-md` from the PATH, otherwise `~/.local/bin/doc-md`) |
| `MEM_DATES_GIT=0` | date undated passages by the note's last write instead of the git commit that wrote their latest line |
| `MEM_POIDS_PERIODE` | weight of the « within the period » ranking when the question contains a date (1.5) |
| `MEM_DB` | index database (default `~/.local/share/mem/<project>.db`, mode 0600) |
| `MEM_INDEX=existant` | search the index as it is, without updating it even if a note has changed (for a hook that has little time); if this memory has no index yet, it is built |
| `MEM_SENS=0` | no search by meaning |
| `MEM_SENS_URL` | Ollama endpoint (`http://127.0.0.1:11434/api/embed`) |
| `MEM_SENS_GARDER=0` | let Ollama unload bge-m3 after 5 minutes |
| `MEM_RECLASSER=0` | no reranking (same as `--fast`) |
| `MEM_RECLASSEUR` | reranker directory |
| `MEM_SYNONYMES` | extra synonym groups (default `$XDG_CONFIG_HOME/mem/synonymes.txt`, or `~/.config/…`) |
| `MEM_RECLASSEUR_SOCKET` | reranking service socket (default `$XDG_RUNTIME_DIR/mem-reclasseur.sock`; never `/tmp`) |
| `MEM_PROJETS` | roots of per-project memories, separated by ":" (default `~/.claude/projects` then `~/.openclaude/projects`) |
| `MEM_POINT_NOTE`, `MEM_POINT_ARCHIVE` | handover note and its archive (`project/point-de-reprise.md`, `archive/point-de-reprise.md`) |
| `AGENT_NOM` | agent name: `mem add` records it as author, and `mem search` only shows that agent's notes and notes without an author (`--all` for all) |
| `MEM_RETROUVER_DB` | `mem recall` database (otherwise `~/.local/share/mem/conversations.db`) |
| `MEM_RETROUVER_SOURCE` | transcripts folder (otherwise `~/.claude/projects`) |
| `MEM_RETROUVER_POIDS_SENS` | weight of meaning in `mem recall` fusion (0.5) |
| `MEM_UTILISATEUR` | name shown for your messages (otherwise `~/.config/mem/utilisateur`, or "user") |
| `MEM_CODE_DB` | `mem code` database (otherwise `~/.local/share/mem/<repo>.code.db`) |
| `MEM_CODE_EXT` | extensions read by `mem code`, comma-separated (`.py,.yaml,.yml,.sh,.js,.ts,.toml,.html`) |
| `MEM_CODE_REGROUPE` | target size of `mem code`'s grouped passages, in characters (1500; 0: never grouped) |

## Synonyms, dates and conventions

Project-specific synonyms: one group per line, words separated by commas.
```
reviewer, review, code-review
container, vm, proxmox
```

Dates and stop words are understood in French and in English (« 12/11 », « 12 novembre », November 12,
two days ago…). The built-in synonyms are French only: English notes are searched by words and by meaning,
and you can add your own synonyms (above).

A question asking for the "latest", "current" or "recent" state (« dernier », « actuel », « récent ») is neither
searched by meaning nor reranked: dates matter more than closeness of meaning there, and `mem` puts the most recent passages first.

Recognized conventions: the YAML front matter of Claude Code notes (`name`, `description`,
`metadata.type`), dates at the start of an entry (`- 08/11 …`, `## 2026-11-08`), and handover notes
("POINT DE REPRISE") treated as a log: their old passages rank below rules, unless the question asks
for the "latest" (« dernier ») state.

The file the agent already loads at every session is left out of default searches: `MEMORY.md` at the root of the
memory folder, or `memory_summary.md` if there is one (Codex). So is a note whose header says `type: index`: `mem status`
lists it, and `mem search` mentions it when it finds nothing. `mem bench` exits with code 3 if a question expects such a
note, since the score is then wrong, and with code 2 if an expected note does not exist.

A video transcript kept in a note, with one timed sentence per line (`> 12:34 text`), is cut into passages of
about 1,200 characters, always at the start of a timed line.
