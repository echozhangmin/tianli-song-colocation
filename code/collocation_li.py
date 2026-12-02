#!/usr/bin/env python3
"""Collocation analysis for the node 理 in the song_history corpus.

Method (character-node):
- jieba merges standalone classical 理 into tokens like 即理/理也, so the node
  is defined at the CHARACTER level: every occurrence of 理 in the CJK stream
  of each paragraph (line) of the segmented files.
- Window: +/-5 and +/-10 characters around the node (within the line).
- Collocates: jieba tokens whose character span overlaps the window,
  excluding tokens that contain 理 itself (compound partners like 天理/即理
  are reported separately in the adjacent-bigram table).
- Counting: once per (node occurrence, token) pair.

Report: sources/processed/collocation/理_搭配詞.md
"""
import os
import re
from collections import Counter

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEG = os.path.join(PROJ, "sources", "processed", "jieba")
OUT_DIR = os.path.join(PROJ, "sources", "processed", "collocation")
WINDOWS = (5, 10)
TOP_N = 25
NODE = "理"
CJK = re.compile(r"[\u4e00-\u9fff]")


def iter_lines(book):
    root = os.path.join(SEG, book)
    for dirpath, _, files in os.walk(root):
        for fn in sorted(files):
            if not fn.endswith(".txt"):
                continue
            for ln in open(os.path.join(dirpath, fn)):
                s = ln.strip()
                if not s or s.startswith("#"):
                    continue
                toks = [t for t in s.split() if CJK.search(t)]
                if toks:
                    yield toks


def char_bigrams_with_node(book):
    """Adjacent CJK bigrams containing 理 (compound-internal & syntactic)."""
    cnt = Counter()
    for toks in iter_lines(book):
        stream = "".join("".join(c for c in t if CJK.match(c)) for t in toks)
        for run in re.findall(r"[\u4e00-\u9fff]+", stream):
            for a, b in zip(run, run[1:]):
                if NODE in (a, b):
                    cnt[a + b] += 1
    return cnt


def collocations(book, window):
    counts = Counter()
    n_nodes = 0
    for toks in iter_lines(book):
        # map tokens to spans in the CJK character stream
        stream = ""
        spans = []          # (start, end, token, contains_node)
        for t in toks:
            chars = [c for c in t if CJK.match(c)]
            spans.append((len(stream), len(stream) + len(chars), t, NODE in chars))
            stream += "".join(chars)
        node_positions = [i for i, c in enumerate(stream) if c == NODE]
        n_nodes += len(node_positions)
        for p in node_positions:
            lo, hi = p - window, p + window
            for s, e, t, has_node in spans:
                if has_node:
                    continue
                if e > lo and s <= hi:      # span overlaps window
                    counts[t] += 1
    return counts, n_nodes


def md_table(rows, header=("搭配詞", "頻次")):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += [f"| {w} | {c:,} |" for w, c in rows]
    return "\n".join(out)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    books = ["二程集", "四書章句集註"]
    results = {}
    for b in books:
        for w in WINDOWS:
            results[(b, w)] = collocations(b, w)
            print(f"{b} W={w}: nodes={results[(b, w)][1]:,}, "
                  f"types={len(results[(b, w)][0]):,}", flush=True)
    bigrams = {b: char_bigrams_with_node(b) for b in books}

    L = ["# 「理」搭配詞分析", ""]
    L.append("> 語料：`sources/processed/jieba/`（jieba+術語詞典分詞，兩書分卷文件）。")
    L.append("> 節點：字符級「理」的全部出現（jieba 會把文言中獨用的理併入「即理」「理也」等詞內，"
             "故以字為節點）；窗口 ±5/±10 字，不跨段。")
    L.append("> 搭配詞：窗口內覆蓋到的 jieba 詞（不含「理」字的詞；含「理」的複合詞見末表）。")
    L.append("")
    L.append("| 書 | 「理」出現次數（節點數） |")
    L.append("|---|---|")
    for b in books:
        L.append(f"| {b} | {results[(b, WINDOWS[0])][1]:,} |")
    L.append("")

    for w in WINDOWS:
        L.append(f"## 窗口 ±{w} 字")
        L.append("")
        for b in books:
            cnt, _ = results[(b, w)]
            L.append(f"### {b} Top {TOP_N}")
            L.append("")
            L.append(md_table(cnt.most_common(TOP_N)))
            L.append("")
        comb = Counter()
        for b in books:
            comb.update(results[(b, w)][0])
        L.append(f"### 兩書合併 Top {TOP_N}")
        L.append("")
        L.append(md_table(comb.most_common(TOP_N)))
        L.append("")

    L.append("## 附：「理」緊鄰二字組（含理複合詞與句法組合）")
    L.append("")
    L.append("> 「理」前後緊鄰的二字組合，窗口無關；反映構詞（天理、義理）與句法（即理、理也、之理）。")
    L.append("")
    for b in books:
        L.append(f"### {b} Top 30")
        L.append("")
        L.append(md_table(bigrams[b].most_common(30)))
        L.append("")

    path = os.path.join(OUT_DIR, "理_搭配詞.md")
    with open(path, "w") as f:
        f.write("\n".join(L))
    print("wrote", path)


if __name__ == "__main__":
    main()
