#!/usr/bin/env python3
"""Render the 理 collocation analysis as a standalone HTML report.

Reuses the counting functions from collocation_li.py; writes
sources/processed/collocation/理_搭配詞.html (self-contained, inline CSS).
"""
import html
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collocation_li as cl

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(PROJ, "sources", "processed", "collocation", "理_搭配詞.html")


def esc(s):
    return html.escape(str(s))


def table(rows, maxc=None):
    """rows: list of (word, count). Renders with a proportional bar."""
    maxc = maxc or max(c for _, c in rows)
    trs = []
    for w, c in rows:
        pct = c / maxc * 100
        trs.append(
            f'<tr><td class="w">{esc(w)}</td>'
            f'<td class="bar"><div class="fill" style="width:{pct:.1f}%"></div></td>'
            f'<td class="n">{c:,}</td></tr>'
        )
    return ('<table class="ct"><thead><tr><th>搭配詞</th><th></th><th>頻次</th></tr>'
            '</thead><tbody>' + "".join(trs) + "</tbody></table>")


def section(title, anchor_note, content):
    return (f'<section><h2>{esc(title)}</h2><p class="note">{anchor_note}</p>'
            f'{content}</section>')


def main():
    books = ["二程集", "四書章句集註"]
    results = {}
    for b in books:
        for w in cl.WINDOWS:
            results[(b, w)] = cl.collocations(b, w)
            print(f"{b} W={w}: nodes={results[(b, w)][1]:,}", flush=True)
    bigrams = {b: cl.char_bigrams_with_node(b) for b in books}

    css = """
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
    td.n  { width: 4.5em; text-align: right; font-variant-numeric: tabular-nums;
            color: #444; }
    td { border-bottom: 1px solid #e4e0d8; padding: .18rem .4rem; vertical-align: middle; }
    .fill { height: .85em; background: linear-gradient(90deg,#7a9a6e,#a8c69a);
            border-radius: 2px; min-width: 1px; }
    .cols { display: flex; flex-wrap: wrap; gap: 2rem; }
    .cols > div { flex: 1 1 380px; }
    .sum { background: #f0ead9; border: 1px solid #d8cfae; border-radius: 6px;
           padding: .6rem 1rem; display: inline-block; }
    code { background: #eee7d5; padding: 0 .3em; border-radius: 3px;
           font-size: .85em; }
    """

    parts = []
    parts.append(f"<h1>「理」搭配詞分析</h1>")
    parts.append(
        '<p class="note">語料：<code>sources/processed/jieba/</code>（jieba＋術語詞典分詞，'
        '《二程集》70 卷篇、《四書章句集註》30 卷篇）。節點：字符級「理」的全部出現'
        '（jieba 會把文言中獨用的理併入「即理」「理也」等詞內，故以字為節點）；'
        '窗口 ±5／±10 字，不跨段。搭配詞為窗口內覆蓋到的 jieba 詞，不含含「理」之詞'
        '（含「理」複合詞見末節）。</p>')

    n1 = results[(books[0], cl.WINDOWS[0])][1]
    n2 = results[(books[1], cl.WINDOWS[0])][1]
    parts.append(f'<p class="sum">「理」出現次數（節點數）：《二程集》<b>{n1:,}</b>'
                 f'　《四書章句集註》<b>{n2:,}</b></p>')

    for w in cl.WINDOWS:
        blocks = []
        for b in books:
            cnt, _ = results[(b, w)]
            blocks.append(f"<div><h3>{esc(b)} Top {cl.TOP_N}</h3>"
                          + table(cnt.most_common(cl.TOP_N)) + "</div>")
        comb = results[(books[0], w)][0] + results[(books[1], w)][0]
        blocks.append(f"<div><h3>兩書合併 Top {cl.TOP_N}</h3>"
                      + table(comb.most_common(cl.TOP_N)) + "</div>")
        parts.append(section(f"窗口 ±{w} 字",
                             f"窗口內覆蓋到的分詞詞（虛詞居多，反映文言句法；"
                             f"語義搭配見末節緊鄰二字組）。",
                             '<div class="cols">' + "".join(blocks) + "</div>"))

    blocks = []
    for b in books:
        blocks.append(f"<div><h3>{esc(b)} Top 30</h3>"
                      + table(bigrams[b].most_common(30)) + "</div>")
    parts.append(section("「理」緊鄰二字組（構詞與句法組合）",
                         "「理」前後緊鄰的二字組合，窗口無關；反映構詞（天理、義理、窮理）"
                         "與句法（之理、理也、即理），是觀察理學概念最直接的一層。",
                         '<div class="cols">' + "".join(blocks) + "</div>"))

    doc = ("<!DOCTYPE html><html lang=\"zh-Hant\"><head><meta charset=\"utf-8\">"
           "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
           "<title>「理」搭配詞分析</title><style>" + css + "</style></head><body>"
           + "".join(parts) + "</body></html>")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write(doc)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
