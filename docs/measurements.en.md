# Measurements: time, quality, comparison

*Français : [mesures.fr.md](mesures.fr.md) · [back to the README](../README.md)*

## Cost and benefit

We ran the measurements on a laptop (Ryzen 7 8845HS, integrated Radeon 780M, llama.cpp over
Vulkan), with a real memory of 208 notes.

| Mode | Time per search |
|---|---|
| `--fast` (words + meaning) | ~0.3 s |
| reranking, service running | ~11 s (~7 s before bullets were grouped, see below) |
| reranking, CPU only (`--cpu`) | ~17 to 22 s with 10 passages; 20 passages (not measured) should take about twice that, past the 30 s limit: `mem` then gives up and keeps the words + meaning order, so **a search costs 30 s more for no gain**. Without a GPU, turn reranking off: `--fast` or `MEM_RECLASSER=0` |
| older Node.js method, service running | ~6 to 8 s with 10 passages; 20 passages not measured, probably ~12 to 16 s |

Quality, on a **private** benchmark of 200 questions written by another agent from that memory
(paraphrases, situations, past states). MRR: mean of 1/rank of the right note among the first 10 notes
(1 = always first, 0 when it is not there). Measured on 1 and 2 December 2026.

| | 200-question set | 50-question set |
|---|---|---|
| words + meaning | MRR 0.65 (112/200 ranked first) | MRR 0.65 (29/50 ranked first) |
| words + meaning + reranking | MRR 0.78 (144/200 ranked first, 179/200 in the top 10) | MRR 0.79 (37/50 ranked first) |
| words + meaning + reranking, grouped bullets | MRR 0.82 (154/200 ranked first, 179/200 in the top 10) | MRR 0.85 (41/50 ranked first) |

Meaning now weighs as much as words in the merge (it weighed half before): on rephrased questions, words
alone buried the right note that meaning had found, and the reranker never saw it. With 20 passages
reranked instead of 10, the right note reaches the reranker more often. Archived notes stay behind
current ones unless the question is dated or asks for them.

Neighbouring bullets of a note now form a single passage, up to 1,500 characters; a dated bullet always
starts a new one, so it keeps its date. Each passage carries more context: the right note comes first
more often, for direct and rephrased questions alike, at the cost of about 4 s more per search, mostly
because the reranker reads longer passages. Without meaning or reranking, the gain is smaller (MRR 0.53 →
0.56 on the 200-question set). In the output, a long passage shows its first line and the lines that
contain the searched words.

These figures cover a single corpus, in French, from a single project, and the reranker, the meaning
weight and the number of passages were chosen on these sets. Before relying on reranking, try it on your own questions with `mem bench` (format in
[exemples/questions.tsv](../exemples/questions.tsv)).

These measurements are about notes. Those for conversations are in [Finding a past conversation](recall.en.md),
those for code in [Searching code](code.en.md).

## Compared with open-source tools

While `mem` was taking shape, we set it against open-source
tools, on the same memory of notes **in French** and the same questions. MRR: mean of 1/rank of the
right note in the first 10 notes found (1 = always first), computed the same way on both sides, except
against basic-memory, where `mem` was judged on its first 10 passages (at most two per note), a slightly stricter
rule for it. The `mem` figure is that of its version on the day of the test: it has improved since (see above).

| Tool | Measure | Takeaway |
|---|---|---|
| **basic-memory** 1.0.0 | MRR 0.41 at best, against 0.69 for `mem` the same day (200 questions) | right note first 60 times out of 200; default embedding model (bge-small-en, **English**), not replaced |
| **qmd** 2.9.0 | MRR 0.60 at best, against 0.71 for `mem` the same day (200 questions) | the gap is mostly on **rephrased questions** (0.39 against 0.59); its word search (`qmd search`, whole question) requires every word: 6 questions out of 200 ranked first; its query rewriting (default model) mixes **English** into the French in about one rewrite out of four and **lowers** the score (0.60 → 0.57); with a multilingual embedding model (Qwen3-Embedding-0.6B), the modes tried stay below 0.60 |
| **Hindsight** | on **20 questions** only: right note first 13 times, against 18 for `mem` | needs a **language model** to learn the notes (2.6 million tokens for 194 notes); default embedding model is **English only**, replaced for the test by a multilingual one (multilingual-e5-small) |
| **memtomem** 0.7.12 | on code: **even** with `mem code` once plugged into our reranker | details in [Searching code](code.en.md) |

These are measurements on **our use case**, on a **private** benchmark you cannot rerun, not a ranking
of these tools: they also do things `mem` does not (Hindsight writes summaries, for instance). To
compare on your own notes, write your questions and run `mem bench`.
