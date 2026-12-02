# Research Proposal: A Collocation Analysis of *Tianli* in the Cheng–Zhu Corpus

**Zhang Min**

## 1. Background and Problem

*Li* 理 is the central concept of Cheng–Zhu Neo-Confucianism, yet its meaning has always been expounded chiefly through philosophical interpretation: either following definitional formulas such as "nature is *li*" (*xing ji li ye* 性即理也), or reconstructing the Cheng–Zhu position through paired concepts—*li* and *qi*, *tianli* 天理 and *renyu* 人欲. The conclusions of such studies rest on the interpreter's learning; they are difficult for others to verify, and the same text often yields divergent readings. Yet what *li* refers to is precisely the entry question of Neo-Confucian studies, and the reliability of its answer bears on the understanding of the whole system. Corpus linguistics suggests another path: J. R. Firth's dictum that "you shall know a word by the company it keeps" implies that a word's meaning can be read off from the company it habitually keeps. This study therefore proposes a collocation analysis of *tianli* in the primary literature of the Cheng brothers and Zhu Xi, aiming to give this old question a quantifiable, replicable layer of evidence—and, at the same time, a concrete case of digital-humanities method brought to bear on a Chinese philosophical concept.

## 2. Research Questions

(1) With which words does *tianli* form strong collocations in the Cheng–Zhu corpus, and can that collocational structure show how its meaning is built? (2) Is there a measurable distributional difference between the Chengs' use of *tianli* and Zhu Xi's?

## 3. Method Design

The choice of node word is the methodological key. A pilot experiment will first test the single character *li* as node: the windows will fill with function words—*zhi* 之, *ye* 也, *er* 而—and the resulting list will read like an inventory of ingredients. Switching to the concept word *tianli* is expected to yield a network of relations instead.

The formal pipeline is planned as follows. Texts will be segmented with the jieba tokenizer, loaded with a custom Neo-Confucian term dictionary so that *tianli* is fixed as a single token (the dictionary remains extensible). Co-occurrence will be counted within windows of ±5 and ±10 words inside each paragraph, with a minimum of three co-occurrences for inclusion. Collocational strength will be measured three ways and cross-checked: mutual information (exclusive attraction), Dunning's log-likelihood G² (combining frequency and attraction), and LogDice (largely independent of corpus size, maximum ≈ 14). Every collocate that enters the discussion will be checked against its full set of KWIC concordance lines, so that every statistical claim can be traced back to the source text.

## 4. Corpus

The corpus falls into two groups, both transcribed from Chinese Wikisource. The Cheng group comprises the main components of the *Er Cheng ji*: the *Yishu* (25 *juan* plus appendix), the *Waishu* (12), the *Cuiyan* (2), the *Wenji*, the *Zhouyi Chengshi zhuan*, and the *Jingshuo* (7)—roughly 0.99 million characters. The Zhu Xi group comprises his major surviving works: the *Sishu zhangju jizhu*, the *Zhuzi yulei* (140 *juan*), the *Jinsilu*, the *Sishu huowen* (39 *juan*), and the *Yanping dawen*, among others—roughly 2.85 million characters. The quality limits are stated plainly: the *yulei* is proofread to only about half; the Siku editions are unpunctuated and passed through Qing editorial hands; Zhu Xi's correspondence is not yet available. For statistics of high-frequency co-occurrence these scattered errors are random noise, but every formal quotation must be checked against the Zhonghua shuju punctuated editions.

## 5. Expected Outcomes and Significance

Four outcomes are expected: (1) a complete quantified list of *tianli*'s strong collocates (three measures, two windows); (2) a test of whether *renyu* is the shared first opposite term, quantifying how deeply "preserve *tianli*, extinguish *renyu*" is built into the source texts themselves; (3) a comparison of the Cheng and Zhu collocational profiles, testing the hypothesis of a "peril-and-recovery" register versus a "pervasive flow" register; (4) a reproducible pipeline and a KWIC concordance bank available for checking and extension.

The methodological significance is demonstrative: for the core concepts of Neo-Confucianism, collocation analysis can turn "meaning" from an interpretive assertion into a replicable distributional fact; a concept word beats an abstract single character as node; multiple measures beat a single frequency count. If the hypothesis holds, the same pipeline extends to further concepts and concept-pairs—*li* and *qi*, the mind of the Way and the mind of man, the investigation of things—establishing a word-by-word checkable empirical layer for Song–Ming intellectual history.

## 6. Anticipated Difficulties and Responses

Four difficulties are foreseeable. (1) Uneven corpus quality (half-proofread *yulei*; Siku tampering): conclusions will be restricted to high-frequency co-occurrence, and every single quotation will be checked against the punctuated editions. (2) Tokenizers built for modern Chinese, while the classical-Chinese tool jiayan segments too finely: a custom term dictionary will strengthen jieba, with a character-level node as robustness check. (3) Strong-collocation lists easily drowned by high-frequency function words: three measures will be used in parallel—MI to surface exclusive attraction, G² to rule out chance, LogDice to resist corpus-size differences. (4) *Tianli* carries philosophical and everyday senses alike (grain patterns, geography, "to manage"): KWIC lines will be read one by one to distinguish senses, followed by stratified counting.

## References (proposed)

Cheng Hao and Cheng Yi, *Er Cheng ji*, punctuated by Wang Xiaoyu (Beijing: Zhonghua shuju, 1981). Li Jingde (comp.), *Zhuzi yulei*, punctuated by Wang Xingxian (Beijing: Zhonghua shuju, 1986). Zhu Xi, *Sishu zhangju jizhu* (Beijing: Zhonghua shuju, 1983). J. R. Firth, *Papers in Linguistics 1934–1951* (London: Oxford University Press, 1957). P. Rychlý, "A lexicographer-friendly association score for word collocation extraction," *COLING 2008*.
