# Statement on the Use of AI Tools

This paper was prepared with AI assistance. The use is declared here in
full, task by task, in the interest of transparency.

**Tool**: the opencode AI coding assistant, powered by the GLM large
language model (Z.ai). All AI-assisted work below was done under the
author's direction, and all outputs were reviewed by the author.

**Tasks performed with AI assistance**

1. *Corpus construction.* Writing and running Python scripts that
   download texts from Chinese Wikisource, strip wiki markup, and
   produce the cleaned, per-juan corpus used in the study
   (≈3.84 million characters: the *Er Cheng ji* and Zhu Xi's major
   works).
2. *Computation.* Writing and running the analysis scripts: jieba
   tokenization with a custom Neo-Confucian term dictionary (with
   jiayan used as a classical-Chinese cross-check), co-occurrence
   counting in ±5/±10-word windows, and the MI / G² (Dunning
   log-likelihood) / LogDice computations, plus KWIC concordance
   extraction.
3. *Verification.* Locating every quoted passage in the corpus and
   checking its juan attribution; the collocation statistics were
   cross-checked across three association measures.
4. *Drafting and translation.* The paper's structure and prose were
   developed in collaboration with the AI, and the English version
   was produced with AI translation assistance; the author edited
   both versions afterwards.

**Tasks performed by the author**

The research question (the meaning of *tianli* in Cheng–Zhu texts);
the methodological choices (node word, window sizes, association
measures, the two-corpus comparison); the reading of the KWIC
evidence and the interpretation of the results; revision and final
editing of both language versions; and responsibility for the whole,
including the accuracy of all quotations (which should be checked
against the Zhonghua shuju punctuated editions before formal
scholarly citation).

**Reproducibility**

Every number reported in the paper is produced by scripts operating on
the corpus. The pipeline scripts and statistical outputs are kept in
the project repository, so that all counts and rankings can be
recomputed and checked by anyone.

*Zhang Min*
