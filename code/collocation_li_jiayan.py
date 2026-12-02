#!/usr/bin/env python3
"""Collocation analysis for node 理 over the jiayan segmentation.

jiayan (甲言) is built for classical Chinese, so here the node is the
standalone TOKEN 理 (unlike the jieba run, where 理 had to be defined at
character level). Windows: +/-5 and +/-10 CJK tokens, paragraph-bound.
Collocates: CJK tokens other than the node.

Also reports (a) multi-char tokens containing 理 (compound merges, e.g. 天理,
which jiayan's unsupervised n-gram tokenizer only sometimes merges), and
(b) character-level adjacent bigrams containing 理 for the compound/syntax
view.

Output: sources/processed/collocation/理_搭配詞_jiayan.{md,html}
"""
import html
import os
import re
from collections import Counter

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEG = os.path.join(PROJ, "sources", "processed", "jiayan")
OUT_DIR = os.path.join(PROJ, "sources", "processed", "collocation")
WINDOWS = (5, 10)
TOP_N = 25
NODE = "理"
CJK = re.compile(r"[\u4e00-\u9fff]")
BOOKS = ["二程集", "四書章句集註"]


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


def collocations(book, window):
    counts = Counter()
    compounds = Counter()
    n_nodes = 0
    for toks in iter_lines(book):
        for t in toks:
            if len(t) > 1 and NODE in t:
                compounds[t] += 1
        idxs = [i for i, t in enumerate(toks) if t == NODE]
        n_nodes += len(idxs)
        for i in idxs:
            for d in range(1, window + 1):
                for j in (i - d, i + d):
                    if 0 <= j < len(toks) and toks[j] != NODE:
                        counts[toks[j]] += 1
    return counts, n_nodes, compounds


def char_bigrams(book):
    cnt = Counter()
    for toks in iter_lines(book):
        stream = "".join("".join(c for c in t if CJK.match(c)) for t in toks)
        for run in re.findall(r"[\u4e00-\u9fff]+", stream):
            for a, b in zip(run, run[1:]):
                if NODE in (a, b):
                    cnt[a + b] += 1
    return cnt


def md_table(rows):
    out = ["| 搭配詞 | 頻次 |", "|---|---|"]
    out += [f"| {w} | {c:,} |" for w, c in rows]
    return "\n".join(out)


def html_table(rows, maxc=None):
    maxc = maxc or max(c for _, c in rows)
    trs = [f'<tr><td class="w">{html.escape(w)}</td>'
           f'<td class="bar"><div class="fill" style="width:{c / maxc * 100:.1f}%"></div></td>'
           f'<td class="n">{c:,}</td></tr>' for w, c in rows]
    return ('<table class="ct"><thead><tr><th>搭配詞</th><th></th><th>頻次</th>'
            "</tr></thead><tbody>" + "".join(trs) + "</tbody></table>")


CSS = """
body { font-family: 'PingFang TC','Songti TC','Noto Serif TC',serif;
       max-width: 900px; margin: 2rem auto; padding: 0 1rem;
       color: #222; background: #faf9f6; line-height: 1.6; }
h1 { font-size: 1.6rem; border-bottom: 3px double #8a7; padding-bottom: .4rem; }
h2 { font-size: 1.25rem; margin-top: 2.2rem; color: #35502b; }
h3 { font-size: 1.05rem; margin-top: 1.4rem; }
.note { color: #666; font-size: .85rem; }
table.ct { border-collapse: collapse; margin: .6rem 0 1.4rem; width: 100%; }
table.ct th { text-align: left; font-size: .85rem; color: #555;
              border-bottom: 1px solid #bbb; padding: .2rem .4rem; }
td.w  { width: 5.5em; font-size: .95rem; }
td.bar { width: auto; }
td.n  { width: 4.5em; text-align: right; font-variant-numeric: tabular-nums; color: #444; }
td { border-bottom: 1px solid #e4e0d8; padding: .18rem .4rem; vertical-align: middle; }
.fill { height: .85em; background: linear-gradient(90deg,#7a9a6e,#a8c69a);
        border-radius: 2px; min-width: 1px; }
.cols { display: flex; flex-wrap: wrap; gap: 2rem; }
.cols > div { flex: 1 1 380px; }
.sum { background: #f0ead9; border: 1px solid #d8cfae; border-radius: 6px;
       padding: .6rem 1rem; display: inline-block; }
code { background: #eee7d5; padding: 0 .3em; border-radius: 3px; font-size: .85em; }
"""


def main():
    results, compounds, bigrams = {}, {}, {}
    for b in BOOKS:
        for w in WINDOWS:
            counts, n, comp = collocations(b, w)
            results[(b, w)] = (counts, n)
            compounds[b] = comp
            print(f"{b} W={w}: nodes={n:,}, types={len(counts):,}", flush=True)
        bigrams[b] = char_bigrams(b)

    note = ("語料：<code>sources/processed/jiayan/</code>（甲言 jiayan 無監督 N 元語法分詞，"
            "古漢語專用）。節點：獨立成詞的「理」；窗口 ±5／±10 詞（僅漢字詞，不跨段）；"
            "搭配詞不含節點本身。甲言分詞以單字為主，±N 詞 ≈ ±N 字，可與 jieba 版結果直接對照。")
    L, H = [], []
    L.append("# 「理」搭配詞分析（jiayan 甲言）")
    L.append("")
    L.append("> " + note)
    L.append("")
    n1 = results[(BOOKS[0], WINDOWS[0])][1]
    n2 = results[(BOOKS[1], WINDOWS[0])][1]
    L.append(f"| 書 | 「理」節點數 |")
    L.append("|---|---|")
    for b in BOOKS:
        L.append(f"| {b} | {results[(b, WINDOWS[0])][1]:,} |")
    L.append("")

    H.append("<h1>「理」搭配詞分析（jiayan 甲言）</h1>")
    H.append(f'<p class="note">{html.escape(note)}</p>')
    H.append(f'<p class="sum">「理」節點數：《二程集》<b>{n1:,}</b>'
             f"　《四書章句集註》<b>{n2:,}</b></p>")

    for w in WINDOWS:
        L.append(f"## 窗口 ±{w} 詞")
        L.append("")
        mblocks, hblocks = [], []
        for b in BOOKS:
            cnt, _ = results[(b, w)]
            L.append(f"### {b} Top {TOP_N}")
            L.append("")
            L.append(md_table(cnt.most_common(TOP_N)))
            L.append("")
            mblocks.append(f"<div><h3>{html.escape(b)} Top {TOP_N}</h3>"
                          + html_table(cnt.most_common(TOP_N)) + "</div>")
        comb = results[(BOOKS[0], w)][0] + results[(BOOKS[1], w)][0]
        L.append(f"### 兩書合併 Top {TOP_N}")
        L.append("")
        L.append(md_table(comb.most_common(TOP_N)))
        L.append("")
        mblocks.append(f"<div><h3>兩書合併 Top {TOP_N}</h3>"
                      + html_table(comb.most_common(TOP_N)) + "</div>")
        H.append(f"<section><h2>窗口 ±{w} 詞</h2>"
                 '<div class="cols">' + "".join(mblocks) + "</div></section>")

    # compound merges + adjacent bigrams
    L.append("## 附 1：含「理」多字詞（甲言切出的複合詞）")
    L.append("")
    L.append("> 無監督 n-gram 偶爾把「理」併入複合詞（此類不作節點）。")
    L.append("")
    for b in BOOKS:
        L.append(f"### {b} Top 15")
        L.append("")
        L.append(md_table(compounds[b].most_common(15)))
        L.append("")

    L.append("## 附 2：「理」緊鄰二字組（字符級）")
    L.append("")
    L.append("> 構詞（天理、義理、窮理）與句法（之理、理也、即理），窗口無關。")
    L.append("")
    for b in BOOKS:
        L.append(f"### {b} Top 30")
        L.append("")
        L.append(md_table(bigrams[b].most_common(30)))
        L.append("")

    H.append('<section><h2>附 1：含「理」多字詞（甲言複合詞）</h2><div class="cols">')
    for b in BOOKS:
        if compounds[b]:
            H.append(f"<div><h3>{html.escape(b)}</h3>"
                     + html_table(compounds[b].most_common(15)) + "</div>")
    H.append("</div></section>")
    H.append('<section><h2>附 2：「理」緊鄰二字組（字符級）</h2><div class="cols">')
    for b in BOOKS:
        H.append(f"<div><h3>{html.escape(b)} Top 30</h3>"
                 + html_table(bigrams[b].most_common(30)) + "</div>")
    H.append("</div></section>")

    doc = ('<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">'
           '<meta name="viewport" content="width=device-width,initial-scale=1">'
           "<title>「理」搭配詞分析（jiayan）</title><style>" + CSS + "</style></head><body>"
           + "".join(H) + "</body></html>")

    os.makedirs(OUT_DIR, exist_ok=True)
    base = os.path.join(OUT_DIR, "理_搭配詞_jiayan")
    with open(base + ".md", "w") as f:
        f.write("\n".join(L))
    with open(base + ".html", "w") as f:
        f.write(doc)
    print("wrote", base + ".md", "and", base + ".html")


if __name__ == "__main__":
    main()
