# Why this tool: the cost of context

*Français : [contexte.fr.md](contexte.fr.md) · [back to the README](../README.md)*

`mem` came out of a cost problem as much as a search problem. In Claude Code, **every turn rereads the
whole context**: the files loaded at startup (CLAUDE.md, MEMORY.md) and the entire conversation.
The bigger the context, the more each turn costs, in money or in quota.

The context is everything the model rereads before answering, on every turn:

1. **Claude Code itself**: its instructions and tool descriptions, about 40,000 tokens for us
   (depending on the version and enabled tools), there from the first turn;
2. **the startup files**: CLAUDE.md (global and project) and MEMORY.md;
3. **the conversation**: your messages, the answers, the files read, the command outputs. It grows on
   every turn, and ends up weighing the most.

Prompt caching lowers the price of this rereading, but you still pay for it, and more so as the
context grows.

In our project, after weeks of work with several agents, three things had grown too big:

- **CLAUDE.md**: 23 KB of rules, reread at every start and after every compaction;
- **MEMORY.md**: 111 lines, 24 KB, loaded into every session as well;
- **conversations**: the 1-million-token window allowed a session to reach 500,000 tokens before
  being compacted, and every turn then reread half a million tokens.

What we did:

1. **A 250,000-token context ceiling** instead of half the 1-million window (500,000): past it, the
   agent writes its handover note and the session is cleared (/clear) or compacted. Each turn then
   costs at most half what it did. We enforce this ceiling with a `Stop` hook that is not included
   here (see the end of [With Claude Code](claude-code.en.md)).
   250,000 is the best trade-off **for our use**: enough room for a long task (reading code, running
   tests, reviews) without clearing the session halfway, small enough to keep each turn reasonable.
   The right threshold depends on the work: with short tasks, a lower threshold saves more; with very large files
   to keep in view, you need more. Adapt it to your needs by watching what your sessions cost.
2. **Startup files cut down to the essentials**: CLAUDE.md from 23 KB to 4 KB (the full old version
   archived), MEMORY.md from 111 to 43 lines (24 KB to 8 KB), older entries moved verbatim into
   `archive/`, nothing lost (checked with `mem check-loss`). These two files are 74% lighter
   (47 KB → 12 KB, roughly 15,000 → 4,000 tokens). Claude Code included, startup goes from about 55,000
   to 44,000 tokens, and those ~11,000 tokens are given back to the conversation: under the same ceiling,
   the agent keeps more messages, code and results in view before it has to go through /clear.
   To do the same on your project: `/alleger-demarrage` (see [With Claude Code](claude-code.en.md)).
3. **`mem` to fetch the rest on demand**: what is no longer loaded up front stays in the notes, and
   the agent searches for it when needed instead of keeping everything in context. A search costs a
   few seconds and a few hundred tokens of results; keeping those notes in context cost their full
   size on every turn.

**Where the savings come from.** Most of the token savings above come from the first two steps:
slimming CLAUDE.md and MEMORY.md, and capping the context at 250k tokens. These are good practices
you can apply without installing `mem`. The tool is mainly there so that what you move out of the
startup files stays within reach.

![Before and after: at worst 500k then 250k tokens reread every turn; startup files 47 KB → 12 KB (−74%); under the 250k ceiling, ~11k tokens given back to the conversation](context.en.svg)

The thresholds are settings, hence exact: compaction around 500,000 tokens before, a 250,000 ceiling after. The startup
figures are orders of magnitude, measured on the first turn of our sessions (the `usage` field of Claude
Code transcripts): 46,000 to 60,000 tokens over 3 sessions before, 37,000 to 45,000 over 11 sessions
after. The share of CLAUDE.md and MEMORY.md is estimated from their size; the rest is Claude Code's own,
which varies with its version and enabled tools (we had also turned off unused connectors). At worst, a
turn used to reread ~500,000 tokens; it now rereads ~250,000 at most.

Without a handover note, a /clear would make the agent forget everything. With `mem handover`, it
writes down where it stands just before; once the conversation is cleared, it rereads that note and
looks up the rest with `mem`.
