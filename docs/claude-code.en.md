# With Claude Code: memory, /compact and /clear

*Français : [claude-code.fr.md](claude-code.fr.md) · [back to the README](../README.md)*

A search tool only helps if the agent remembers to use it, and memory only helps if it survives the
end of the conversation. Claude Code offers two ways to empty the context:

- **/compact** replaces the conversation with a summary written by the model. The session goes on,
  but the summary loses details (commit ids, paths, the reason behind a decision).
- **/clear** starts from an empty conversation. Only files remain: CLAUDE.md, MEMORY.md and the notes.
  It is cheaper (every turn rereads the whole context, which now starts almost empty), and nothing
  depends on a summary that loses details, provided the agent wrote down what it needs to know
  beforehand.

The suggested cycle, with the files in `integration/` (written in French; translate them freely):

1. **Tell the agent when to search**: add `integration/CLAUDE.md.extrait` to your CLAUDE.md
   (global `~/.claude/CLAUDE.md` or the project's).
2. **Before /clear or /compact**: copy `integration/avant-clear.md` into `~/.claude/commands/`,
   then type `/avant-clear`. The agent writes a handover note ("POINT DE REPRISE": verified state,
   work in progress, decisions, next step, "do this first") and files it with `mem handover`: the
   previous note goes **verbatim** into `archive/point-de-reprise.md`, a check makes sure no line was
   lost (otherwise nothing is written), and the memory directory is committed if it is a git repo
   (as `--author` when git has no identity; a failed commit is reported).
3. **Type /clear** (or /compact).
4. **On restart, the hook puts the agent back on track**: install `integration/mem-reprise` on your
   PATH (`install -m 755 integration/mem-reprise ~/.local/bin/`) and merge
   `integration/settings.json.extrait` into `~/.claude/settings.json`. Every session that starts after
   a /clear or /compact gets its text in context: the agent rereads its handover note, does its
   "do this first" section, and searches with `mem` before stating any past state.

**Slimming CLAUDE.md and MEMORY.md (once, then from time to time).** These two files are reread on
every turn; everything else can wait in notes that `mem` finds on demand. Copy
`integration/alleger-demarrage.md` into `~/.claude/commands/` and type `/alleger-demarrage`: the agent
archives each CLAUDE.md verbatim, keeps in it only what must apply on every turn (prohibitions and
safety rules, the reflexes that trigger a search, the essential environment), moves history, incidents,
examples and long procedures into notes, turns MEMORY.md back into an index (one line per lasting rule,
no work state), checks with `mem check-loss` that no line was lost, then tests three searches. Without
the command, you can simply ask your agent: *"Slim down CLAUDE.md and MEMORY.md following
integration/alleger-demarrage.md from mem: archive first, move without rewriting, nothing lost (mem
check-loss), and show me what you kept."* Review its report before relying on it.

```mermaid
flowchart LR
  T["the agent works<br/>and searches with mem"] --> P["/avant-clear<br/>it writes its handover note"]
  G["Stop hook, not included<br/>context ceiling"] -.-> P
  P --> MP["mem handover<br/>previous note archived verbatim,<br/>check, commit"]
  MP --> C["/clear or /compact"]
  C --> H["SessionStart hook<br/>mem-reprise"]
  H --> L["the agent rereads its note<br/>and does its first steps"]
  L --> T
```

`mem` recognizes these notes ("POINT DE REPRISE"): older ones rank below lasting rules, unless the
question asks for the "latest" state. Several agents on one project:
`mem handover --note project/point-<agent>.md --archive archive/point-<agent>.md --author <agent>`,
or `MEM_POINT_NOTE` and `MEM_POINT_ARCHIVE` in each agent's environment (the hook reads
`MEM_POINT_NOTE` too).

We don't ship it, but a `Stop` hook can also watch the context size. Past a threshold, it asks the
agent to run `/avant-clear`, before the session gets too expensive.
