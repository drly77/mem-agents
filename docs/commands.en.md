# `mem` commands

*Français : [commandes.fr.md](commandes.fr.md) · [back to the README](../README.md)*

## All commands

Every command and option has an English name (below) and a French one (`mem chercher`, `--vite`…):
both work. Help and messages follow your locale (French if `LANG` starts with `fr`, English otherwise);
`MEM_LANG=en` or `MEM_LANG=fr` forces one.

- `mem search "who is allowed to deploy?"`: search
- `mem search --fast "database migration"`: no reranking: ~0.3 s
- `mem search --in project/ "relay"`: only this subfolder (or one note: project/x.md)
- `mem search --json "relay" | jq -r .ref`: one JSON line per result, for scripts (also: recall, code)
- `mem search "backup last week"`: a date in the question (November 12, the 12th of November, end of October, 3 weeks ago, 12/11…) brings up what was written at that time
- `mem show project/deploiement.md:12`: show a passage in context, ending with « Linked to: … »
- `mem links project/deploiement.md`: notes it cites (`[[name]]`, `[title](x.md)`), notes citing it, its index line, replacements; `--depth 2` for the notes linked to those (search ranking unchanged). Hook: after an edit to a note, the agent sees the notes citing it (once per session)
- `mem graph "deployment"`: HTML page: the notes found and those they cite or that cite them, to click, drag, zoom (`--depth 2`, `--open`, `--output` F); a local page, no network, with paths and descriptions: do not publish it as is
- `mem add --type feedback "title" < text`: add a note
- `mem status`: notes, passages, lines withheld as secrets
- `mem duplicates`: notes that repeat or contradict each other (by meaning), with the date of each passage. A newer note can say « remplace: old-file-name » (no .md, or project/x) in its header: mem search then lists the old one after it, marked « replaced by … ». In a git repository, an undated passage gets the date of the commit that wrote its latest line (`MEM_DATES_GIT=0` for the file date)
- `mem neighbors project/x.md`: notes that already say what x.md says (hook: `integration/mem-voisins-hook.py`)
- `mem stale`: dead references: path, file, commit, index entry; and references to a replaced (remplace:) or archived note; and notes nothing cites (no other note, no index); a file hash or a commit with a file or repository named on the same line is checked against it, and reported only if it does not match
- `mem bench questions.tsv`: top 1, top 3, MRR on your own questions
- `mem recall "why did we drop the old relay?"`: past conversations (Claude Code transcripts), see [recall.en.md](recall.en.md)
- `mem recall --show 1a2b3c4d:120`: that message and its neighbors (on a line with no message: the nearest one)
- `mem code "where is scheduled sending handled"`: in the current repository's code, see [code.en.md](code.en.md)
- `mem handover point.md`: new handover note before /clear or /compact
- `mem selftest`: the self-test, in a throwaway memory
- `mem check-loss BEFORE AFTER`: checks that nothing is lost between two copies of a notes folder
- `mem index`: rebuilds the index right away (a search updates it anyway)

`mem COMMAND --help` lists the options of each.

## See the links: `mem graph`

`mem graph "deploy" --open` opens the notes found in your browser, with the notes they cite and the notes that
cite them. Click a note to see its description and its links; a replaced note is linked by a dashed line.

![mem graph on a demo memory: the notes found for "deploy", their links, and the side panel of the selected note](graph.png)

*A demo memory with made-up notes. The page is a single local file that loads nothing from the network; it holds
your paths and note descriptions, so do not publish it as is.*

## Passages, not an answer

**`mem` stops at search.** A RAG pipeline retrieves passages, pastes them into the model's prompt on
its own, and has the model write an answer from them. `mem` only does the first step: it is a command the agent runs when it needs it, just as it would run `grep`. But `grep`
only finds what matches the pattern it is given, exact words or a regular expression: a passage that
says the same thing in other words escapes it unless those words were anticipated in the pattern;
`mem` can find it by meaning. It returns passages
ranked from most to least relevant, with their location (`note:line`); no model writes an answer, and nothing is added to the prompt behind the
agent's back. The agent reads the passages, opens the note if needed, and cites it. The reranker
only reorders results, it never generates text. The hooks provided, all optional (see [With Claude Code](claude-code.en.md)), only add short notices
to the context: the names of similar notes after a note is written, and, after /clear, a reminder to
reread the handover note.

**Notes and conversations.** `mem` gives an agent a durable, checkable memory:
rules, decisions, the state of a piece of work, the handover before /clear. Whatever matters is
written in a note that a person can read, correct and commit, and every answer points back to
`note:line`. For something that was only said in an old conversation and never written down (the
reason for a decision, the user's exact words), `mem recall` searches Claude Code transcripts
separately (see [Finding a past conversation](recall.en.md)): notes stay the working memory, transcripts a history you look things up in.

## A written answer: `mem synthesize`

`mem synthesize "…"` hands over to a separate tool, `mem-synthese`, which is **not included** here; if it is not
installed, the command says so and stops. It is the only command that calls a remote model: the question is sent
unfiltered, with excerpts of the notes found. All the others stay on the machine.
