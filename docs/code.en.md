# Searching code: `mem code`

*Français : [code.fr.md](code.fr.md) · [back to the README](../README.md)*

```
mem code "where do we check that the HTTPS certificate is about to expire"   # in the current git repository
mem code --fast "mailbox lock"                                               # without the reranker
mem code --repo ~/projects/app --in app/services "scheduled sending"
mem code --index                                                             # index everything at once
```

The same search as for notes (words, meaning, reranker), over a repository's code. An agent looking
for "where is the code that does X" without knowing its names usually fires off `grep`s by guesswork;
`mem code` gives it the files and lines to read.

What is read: files tracked by git (`.py`, `.yaml`, `.yml`, `.sh`, `.js`, `.ts`, `.toml`, `.html`);
outside a git repository, the tree without hidden folders or dependencies (`node_modules`, `venv`…).
Never a symbolic link, a minified file (`.min.`) or a file over 1 MB. Python is cut by function,
class and method (decorators included), the rest by blocks; small neighboring pieces are grouped up
to about 1,500 characters. Code is indexed as is, without the notes' secret filter: the index holds
nothing the repository does not already show (outside git, a secrets file that is not hidden would
be read; point `--repo` at the code folder only).

The index is separate (`~/.local/share/mem/<repo>.code.db`, 0600) and is refreshed on the next
search when a file changes. The first time, meaning takes a while: about 6 minutes for 200 files. A
git worktree has its own word index but reuses the main repository's vectors: it is ready in a few
seconds.

Measured on a 200-file application (Python and YAML), with two sets of 40 "where is the code
that…" questions, worded without the code's names:

- **set 1**: written by the agent that built `mem code`, while reading the code; it was used to tune
  the reranker (20 passages of 600 characters);
- **set 2**: written afterwards by another agent, on other files, from their docstrings, without
  seeing the results. More rewordings: it is harder (`grep` drops to 0.26).

Figure shown: MRR, the mean of 1/rank of the first right file (1 = always first; one question out
of 40 weighs about 0.02).

| | set 1 | set 2 |
|---|---|---|
| mechanical `grep` of the question's words | 0.34 | 0.26 |
| **memtomem** 0.7.12 (hybrid, bge-m3) | 0.75 | 0.78 |
| **memtomem** + mem's reranker | 0.91 | 0.93 |
| `mem code --fast` | 0.87 | 0.78 |
| `mem code` | 0.94 | 0.90 |

On set 2, `mem code` misses 3 questions that **memtomem** partly recovers: rewordings sharing no word
with the code ("a padlock on the disk" for a file lock). The right file then does not make it into
the 20 candidates mem hands to the reranker, which therefore cannot lift it. On set 1 it is the other
way round; on average, `mem code` and **memtomem** with our reranker are even
(0.92).

**What about graphify?** **graphify** does a different job: it turns a folder (code, docs, images…) into a
**queryable knowledge graph**, for instance to **understand the architecture** of a codebase you are new to
(its own words); `mem code` is for **finding the file** that does something. The two complement each other,
like **Obsidian** and `mem` for notes: Obsidian is where notes are written and linked, `mem` is how you find
the right one. We still asked our 80 "where is the code that…" questions to `graphify query` (0.4.23, graph
built by `graphify update`, no language model; its mode enriched by a language model was not tried): its
answer is a piece of the graph, not a ranked list of files, and it rarely led to the right file (first once
out of 80; the same file, one of the most connected in the repository, came first on 57 questions). That is
not what graphify sets out to do, so it is not in the tables, next to the other tools.

Time per search: 0.3 s with `--fast`, about 6 s with the reranker (20 passages rescored,
as for notes). Grouping small pieces was chosen after running set 2 (it scored 0.85 without), so that set is
no longer fully neutral. These figures come from a single repository. The questions are in French.

**With an agent.** Same repository, 20 questions from set 2, a Claude Sonnet agent in an isolated
session (`claude -p`): on one side Claude Code's read and search tools (Read, Grep, Glob), on the
other the same plus `mem code`.

| | agent + grep | agent + `mem code` |
|---|---|---|
| right file found | 18/20 | 19/20 |
| tool calls (total; median per question) | 62; 2.5 | 29; 1 |
| turns | 3.5 | 2 |
| tokens written by the agent | 13.3k | 8.2k |
| cost of the 20 sessions | $1.29 | $1.06 (−18%) |
| median session time | 10 s | 14 s |

In 17 sessions out of 20, a single `mem code` was enough to answer. An agent that knows how to
search already does far better than the bench's mechanical `grep`: the gain is mostly in calls,
turns and tokens; accuracy is about the same (19/20 against 18/20, a single question apart). Each reranked search costs about 6 s, hence the slightly longer
time. A small trial: 20 questions, one model, one repository.
