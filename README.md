# Strong Collocates of *Tianli* 天理 in the Cheng–Zhu Corpus

Supporting materials for the paper **"A Concept in Its Company: Strong
Collocates of *Tianli* 天理 in the Cheng–Zhu Corpus"** (Zhang Min).

A corpus-based study of what *tianli* 天理 (Heavenly Principle) means in
the works of the Cheng brothers and Zhu Xi: collocation analysis with
node word *tianli*, windows of ±5/±10 words, association measures
(MI, Dunning's G², LogDice), and KWIC verification of every strong
collocate.

## Contents

| Path | Description |
|------|-------------|
| `paper/tianli_collocation_paper_EN.md` | The paper (Markdown source) |
| `paper/tianli_paper_EN.pdf` | The paper (typeset PDF) |
| `analysis/天理_搭配詞.md` / `.html` | Strong-collocation tables for both corpora (raw frequency, MI, G², LogDice; windows ±5/±10) plus KWIC sample |
| `analysis/天理_强搭配_KWIC.md` / `.html` | Per-collocate KWIC concordance bank: every close co-occurrence line, word by word |
| `corpus/` | The full Cheng–Zhu corpus: *Er Cheng ji* (all components) and Zhu Xi's major works, 308 per-juan files, ≈3.84M characters |
| `proposal/` | Research proposal (md + pdf), Chinese and English versions |
| `code/` | Reproducible pipeline: Wikisource fetcher, wikitext-to-Markdown converter, segmenters (jieba with custom dictionary; jiayan), collocation and KWIC scripts |
| `STATEMENT-ON-AI-USE.md` | Declaration of AI-assisted tasks and author responsibilities |

## Key findings

1. **人欲 *renyu* (human desire) is the No. 1 strong collocate in both
   corpora.** In Zhu Xi's works, 354 of *renyu*'s 388 occurrences (91%)
   fall within ±10 words of *tianli* (LogDice 12.80, G² = 1922).
2. The Chengs speak of *tianli* in a **peril-and-recovery** register
   (*mieyi* 滅矣, *weichang wang* 未嘗亡, *jubei* 具備 — all traceable
   to *Yishu* 2); Zhu Xi speaks of its **pervasive flow** (*liuxing*
   流行, *hunran* 渾然, *mofei* 莫非 — e.g. the Zeng Dian commentary's
   "tianli flows forth, filling every place").
3. Zhu Xi quantifies: "not a hair's breadth may be subtracted, not a
   hair's breadth added" (*Yulei* 84), while the Chengs refuse
   quantification of *tianli* itself (*Yishu* 2: "not preserved for
   Yao's sake nor destroyed for Jie's").

## Data provenance

Source texts are transcriptions from
[Chinese Wikisource](https://zh.wikisource.org/) (CC BY-SA 4.0):
the *Er Cheng ji* (≈0.99M characters) and Zhu Xi's major works
(≈2.85M characters). Details, scripts, and the full segmented corpus
live in the parent project. Quotations are cited to *juan*; the
Wikisource transcriptions should be checked against the Zhonghua shuju
punctuated editions before formal scholarly citation.

## Corpus and license

`corpus/` contains the full study corpus, transcribed from
[Chinese Wikisource](https://zh.wikisource.org/) and shared under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), with
per-file source links and retrieval dates in each file's header.
Known quality caveats are documented in `corpus/二程集/README.md` and
`corpus/朱熹/README.md` (e.g. the *Zhuzi yulei* transcription is only
~50% proofread; Siku editions are unpunctuated and were edited by Qing
compilers). Quotations should be checked against the Zhonghua shuju
punctuated editions before formal scholarly citation.
