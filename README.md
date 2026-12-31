# mem — search your agents' memory, and your Markdown notes

*Français : [README.fr.md](README.fr.md)*

`mem` finds what your coding agents already wrote down, even when the question does not use the words of the note. It
searches your own Markdown notes the same way: an **Obsidian** vault, a **Logseq** folder, or any folder of `.md` files.
It is a single Python script that searches on your machine and says where each passage is written (`note:line`).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/storyboard-court.en.sombre.png">
  <img alt="Four drawings. grep only sees its own words: it looks for “deploy” and misses the note that says “release to prod”. Two paths, one ranking: mem searches by words and by meaning, then merges. Passages, not an answer: each result gives its note and line. /clear, then resume: the conversation is cleared, the agent rereads its note and carries on." src="docs/storyboard-court.en.png">
</picture>

- The whole story of `mem`, twelve shots: [image](docs/storyboard.en.png) or [web page](https://drly77.github.io/mem-agents/storyboard.en.html)
- The agent team it comes from, sixteen slides: [PDF](docs/team.en.pdf) or [web page](https://drly77.github.io/mem-agents/team.en.html)

## Try it in two minutes

You need git and Python 3.11 or later, nothing else. The repository holds a small sample memory, that of an imaginary shop, with
notes in French:

```
git clone https://github.com/drly77/mem-agents && cd mem-agents
MEM_DIR=exemples/memoire ./mem search --fast "who is allowed to deploy?"
```

Among the answers:

```
project/deploiement.md:8  [project] 2026-11-13  deploiement
    Seule la CI met en production : un humain ne lance jamais le script de déploiement à la main.
    La branche main est déployée chaque soir à 19 h, si la revue de code est approuvée et la suite verte.
```

("Only the CI deploys to production: a human never runs the deploy script by hand.") Without numpy and Ollama, `mem`
says so and searches by words only; the order of the answers may then change. The index goes to `~/.local/share/mem/`,
the notes are left untouched. For your own notes: [Install](#install).

## What `mem` does, and what it does not

**Claude Code**, like **OpenClaude**, keeps a memory for each project. It is a set of Markdown notes in
`~/.claude/projects/<project>/memory/`, plus a `MEMORY.md` index the agent rereads at every session.
With a handful of notes, that works fine. Past a few dozen, the agent can no longer reread
everything: it falls back to `grep`, and misses what was written in other words.

`mem` is a single Python script that searches those notes **locally**:

- **by words**: SQLite FTS5 (BM25), accent-insensitive, titles and descriptions weighted higher;
- **by meaning** (optional): bge-m3 embeddings computed by a local Ollama;
- **with reranking** (optional): the top 20 passages are rescored by Qwen3-Reranker-4B
  which `llama-server` (llama.cpp) keeps loaded and which scores them 10 at a time, with no
  network calls; where the system allows it, it also runs locked out of the network (`unshare -rn`,
  see [Install](#install)).

### Which agents

| Agent | The notes it writes itself | What you need to do |
|---|---|---|
| **Claude Code**, **OpenClaude** | Markdown, one folder per project | nothing: `mem` finds the project's folder |
| **Codex**, with its memory turned on | Markdown, one folder shared by all projects | list that folder: [Codex memory](docs/folders-documents.en.md#codex-memory) |
| **OpenCode** | its documentation describes none | nothing to search there; it can run `mem` on your other notes |

Any agent that runs commands can use `mem`, once its instructions say so: `CLAUDE.md` for Claude Code, `AGENTS.md` for
Codex and OpenCode. `mem recall` only reads Claude Code conversations.

### Not only the agents' memory

Your own notes, or your team's, are searched with the same command, by you or by your agents:

```
# this folder only
mem --dir ~/Obsidian/MyVault search "handover plan"

# list the folder, once
mkdir -p ~/.config/mem
echo ~/Obsidian/MyVault >> ~/.config/mem/dossiers

# from a project: its memory, then your folders
mem search --all "handover plan"
```

There is nothing to install in Obsidian: `mem` reads the `.md` files, and a search changes none of them. An
application that keeps its notes in its own database (Notion, Joplin…) has to export them to Markdown first. Folders to
exclude, `[[note]]` links, folders tracked by git, PDF and Word:
[Your other folders and your documents](docs/folders-documents.en.md).

### What it guarantees, and its limits

The notes stay the only source of truth: `mem` only keeps an index, rebuilt whenever a note changes.
No text leaves the machine; the one exception is `mem synthesize`, which needs a separate tool, not included.

What it does not do:

- **It does not write an answer.** It returns ranked passages; the agent reads them, opens the note and cites it
  ([how this differs from a RAG pipeline](docs/commands.en.md#passages-not-an-answer)).
- **It adds nothing to the prompt behind the agent's back.** It is a command the agent runs, like `grep`. The hooks
  provided are optional and only add short notices.
- **It does not say whether a note is still true.** A passage is a dated clue, to be checked live; `mem stale` only spots
  dead references and notes that are replaced, archived or cited by nothing.

## Commands

Every command also has a French name (`mem chercher`, `mem voir`…). All options:
[docs/commands.en.md](docs/commands.en.md).

| Command | What it does |
|---|---|
| **Search** | |
| `mem search "who is allowed to deploy?"` | the notes, by words and by meaning |
| `mem search --fast "…"` | no reranking: ~0.3 s |
| `mem search "backup last week"` | a date in the question brings up what was written at that time |
| `mem search --all "…"` | the project's memory, then [your other folders](docs/folders-documents.en.md): Obsidian vault, PDF, Word… |
| `mem recall "why did we drop the old relay?"` | [past Claude Code conversations](docs/recall.en.md) |
| `mem code "where is scheduled sending handled"` | [the code of the current repository](docs/code.en.md) |
| **Read and link** | |
| `mem show project/deploiement.md:12` | a passage in context, and its linked notes |
| `mem links project/deploiement.md` | what the note cites, and what cites it |
| `mem graph "deployment"` | a [local page to explore](docs/commands.en.md#see-the-links-mem-graph): the notes found and their links |
| `mem neighbors project/x.md` | the notes that already say the same thing |
| **Write and resume** | |
| `mem add --type feedback "title" < text` | one more note; refused if it looks like a secret or repeats an existing note |
| `mem handover point.md` | a new handover note before /clear, the previous one archived verbatim |
| `mem check-loss BEFORE AFTER` | nothing lost between two copies of a notes folder |
| **Maintain and measure** | |
| `mem status` | notes, passages, lines withheld as secrets |
| `mem stale` | references that are dead or point to a replaced note, notes nothing cites |
| `mem duplicates` | notes that repeat or contradict each other |
| `mem bench questions.tsv` | the quality of the answers on your own questions |
| `mem selftest` | the self-test, in a throwaway memory |

## How it works

```mermaid
flowchart LR
  Q["question<br/>mem search"] --> W["word index<br/>SQLite FTS5, BM25"]
  Q --> S["meaning index<br/>bge-m3, local Ollama"]
  W --> F["merge both rankings<br/>RRF"]
  S --> F
  F --> R["rerank the top 20<br/>Qwen3-Reranker-4B, llama-server<br/>mem-reclasseur service, Unix socket"]
  R --> A["ranked passages<br/>note:line"]
  N[("Markdown notes<br/>the only source of truth")] -. "reindexed when they change" .-> W
  N -.-> S
```

- A search never modifies the notes: `mem` keeps an index next to them
  (`~/.local/share/mem/<project>.db`), rebuilt only for the notes that changed.
- Meaning and reranking are optional: without Ollama, search stops at words;
  `--fast` stops after the merge (~0.3 s instead of ~11 s).
- Everything stays on the machine: Ollama runs locally, and the reranker makes no network calls.

## Install

1. **The script** (Python 3.11 or later, tested with 3.11 and 3.12; numpy for search by meaning):
   ```
   install -m 755 mem ~/.local/bin/mem
   mem selftest
   ```
   Run from a project directory (or any subdirectory, worktrees included), `mem` finds that
   project's Claude Code memory. Elsewhere: `--dir` or `MEM_DIR`. It never opens another
   project's memory by default.
   `mem --dir ~/code/other-project search "…"` searches that project's memory from anywhere
   (`--dir ~/code/other-project code "…"` searches its code); a line on stderr names the memory
   used. A git repository without a Claude Code memory is refused instead of being indexed.

2. **Search by meaning** (optional): a local [Ollama](https://ollama.com), then `ollama pull bge-m3`.
   Without Ollama, `mem` searches by words only, without error.

3. **Reranking** (optional):
   ```
   cd reclasseur && ./installer.sh --service
   ```
   The script downloads `llama-server` (llama.cpp b12128, the official Linux x86_64 Vulkan build) and
   the Qwen3-Reranker-4B Q4_0 model from Hugging Face (2.4 GB), checks their SHA-256, runs a test, and,
   with `--service`, enables a systemd user unit that keeps the model loaded and answers on a Unix
   socket only the user can open. No GPU: `--cpu`. With another llama.cpp build (CUDA, ROCm, ARM…):
   `--llama-server PATH`. The installer is written for Linux.
   When the service is stopped, `mem` ranks by words and meaning only, and says so.

   On some systems (Ubuntu 24.04 for instance), unprivileged user namespaces are blocked: `unshare -rn`
   fails, and the installer then writes the unit without it. The reranker makes no network calls anyway;
   `unshare` is only a second barrier.

   The older method, through Node.js and node-llama-cpp (`installer-node.sh`), still works, about twice
   as slow: there the model scores passages one at a time.

## With Claude Code

A search tool only helps if the agent remembers to use it, and a memory only if it survives the end of the
conversation. The `integration/` folder covers both (its files are written in French; translate them freely):

1. **Tell the agent when to search**: a few lines to add to your CLAUDE.md.
2. **Before /clear or /compact**: `/avant-clear`, and the agent writes down where it stands; `mem handover` archives the
   previous note verbatim.
3. **Type /clear** (or /compact).
4. **On restart**: a hook asks the agent to reread its note and carry on.

The full procedure, and how to slim down CLAUDE.md and MEMORY.md without losing anything, are in
[docs/claude-code.en.md](docs/claude-code.en.md). The token savings come mostly from that slimming and from a context
ceiling, not from `mem`: [docs/context.en.md](docs/context.en.md) has the details.

## Results

On a real memory of 208 notes in French, with 200 questions written by another agent, on 1 and 2 December 2026:

| | Right note first | MRR | Time per search |
|---|---|---|---|
| words and meaning (`--fast`) | 112 of 200 | 0.65 | ~0.3 s |
| with reranking | 144 of 200 | 0.78 | ~7 s |
| with reranking and neighbouring bullets grouped (current version) | 154 of 200 | 0.82 | ~11 s |

MRR: mean of 1/rank of the right note (1 = always first). Times are those of a laptop with an integrated GPU; without a
GPU, reranking is too slow, stay with `--fast`. This is a single, private corpus, and the settings were chosen on it: try
it on your own questions with `mem bench`. Details, and the comparison with basic-memory, qmd, Hindsight and memtomem:
[docs/measurements.en.md](docs/measurements.en.md).

## Secrets

A line that looks like a secret (private key, known token format, `password: …`, URL with credentials,
long random string…) does not enter the index: its value becomes `[masqué]` ("masked"), or the line is dropped,
and `mem status` counts it. This masking relies on recognizable patterns and **lets some through**: a lowercase password inside a
sentence ("the password is hunter") cannot be told apart from "the password is required" and stays
visible. The safest thing is still to never write a secret into agent memory.

Values assigned in Python are masked too, with a type or a prefix, up to the closing quote:
`api_key: str = "…"`, `password = b"…"`. Versions before December 31, 2026 let these through:
if you update one of them, see [CHANGELOG.md](CHANGELOG.md).

## Where `mem` comes from

I work every day with a **multi-agent system**: several Claude Code sessions, each with its own
role (coordination, development, review, operations), that message each other, hand work over and
share the same project memory. `mem` grew out of that experience. The shared memory that keeps
growing, the context reread on every turn, the decisions lost after a /clear: I ran into each
of them before trying to fix them, and the figures in this documentation were measured on that setup.

The code and the documentation were written with these agents. I decide what needs doing, approve
the changes and have the measurements re-run; the agents write the code and the text, review each
other's work and run the tests.

[![A slide from the deck: the human gives the go, a coordinator, developers, a reviewer and operators, around a shared memory](docs/team.en.png)](docs/team.en.pdf)

*The deck: [sixteen slides as a PDF](docs/team.en.pdf), or [as a web page, with comments](https://drly77.github.io/mem-agents/team.en.html).*

## Documentation

| Page | What it covers |
|---|---|
| [Commands](docs/commands.en.md) | every option, `mem graph`, how this differs from a RAG pipeline |
| [With Claude Code](docs/claude-code.en.md) | /clear, /compact, handover note, a slimmer startup |
| [Your other folders and your documents](docs/folders-documents.en.md) | Obsidian, PDF, Word, PowerPoint, Excel |
| [Finding a past conversation](docs/recall.en.md) | `mem recall` |
| [Searching code](docs/code.en.md) | `mem code`, its measurements, the trial with an agent |
| [Measurements](docs/measurements.en.md) | time, quality, open-source tools |
| [Why this tool](docs/context.en.md) | what context costs, and what we cut |
| [Settings](docs/settings.en.md) | variables, synonyms, dates, conventions |

## Repository contents

- `mem`: the script, the only file you need;
- `integration/doc-md`: the sandboxed document converter (markitdown), optional;
- `reclasseur/`: the reranker's installer (llama-server), and the older Node.js method;
- `systemd/`: the reranker's user unit (and the older method's);
- `integration/`: what you need to plug `mem` into Claude Code (CLAUDE.md and settings.json excerpts,
  hooks, the pre-/clear procedure, a slimmer startup);
- `exemples/`: a small sample memory and a question set in `mem bench` format;
- `docs/`: the detailed documentation, the storyboard and the slide deck, in English and in French;
- `CHANGELOG.md`: the changes that ask something of you.

## Licenses

`mem`: MIT (see [LICENSE](LICENSE)). Downloaded at install time and never shipped here:
[llama.cpp](https://github.com/ggml-org/llama.cpp) (MIT, ggml-org); the models bge-m3 (MIT, BAAI), Qwen3-Reranker-4B (Apache 2.0, Qwen) in its GGUF conversion by
[giladgd](https://huggingface.co/giladgd/Qwen3-Reranker-4B-GGUF).

Shipped in `docs/fonts/`, for the pages and images of the documentation: Geist, Geist Mono and Kalam, under the
[SIL Open Font License 1.1](docs/fonts/README.md).
