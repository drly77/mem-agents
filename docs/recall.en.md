# Finding a past conversation: `mem recall`

*Français : [retrouver.fr.md](retrouver.fr.md) · [back to the README](../README.md)*

```
mem recall "why doesn't the backup run from the server"
mem recall --who alice --since 2026-10-01 "VM 112"    # only messages from alice (your user name)
mem recall --show 1a2b3c4d:120                        # the message and its neighbors
mem recall --index                                    # index everything at once (embeddings take a while the first time)
mem recall --status
```

It reads Claude Code transcripts (`~/.claude/projects/<project>/<session>.jsonl`) and keeps only the
conversation: the user's messages (typed or pasted), messages from other sessions (agent to agent)
and the text of the replies. Tool output, system reminders, compaction summaries, skill contents and
subagents stay out. Every line goes through the same secret filter as the notes. Files are read
incrementally (only what was appended); a search embeds at most 300 new passages, `--index` (for
instance hourly from a timer) does the rest.

Ranking: words (BM25) and meaning (bge-m3) fused; meaning counts half as much as words (for notes, as much). Measured on
three small benches of real questions (54 in total, MRR): this setting and an 8 times heavier
meaning weight are even on average (0.71 and 0.69); heavy meaning wins on rephrased questions, loses
on keywords, and loses on the only set held out from tuning (0.67 against 0.78). The reranker gained
nothing there (`--rerank` to try it anyway). These figures come from a single
installation.

A result is a dated clue, never the current state: what was said may have changed since.
The index (`~/.local/share/mem/conversations.db`, 0600) holds your conversations, secrets masked but
everything else in clear: never hand it to a remote service or agent. Only the Claude Code format is
read.

Two optional files: `~/.config/mem/utilisateur` (the name shown for your messages, otherwise "user") and
`~/.config/mem/canaux` (channel prefixes, one per line: "[Lounge — Alice · 101500] text" is then
filed under "alice (Lounge)").
