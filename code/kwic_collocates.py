#!/usr/bin/env python3
"""KWIC concordance lines for the strong collocates of 天理, per book.

Collocate selection: at window +/-5, union of top 12 by LogDice and top 8 by
MI (from the same computation as 天理_搭配詞). For each collocate, extracts
every raw-text line where it occurs within 40 chars of 天理, shown as a
context fragment (both words highlighted). Cap 60 rows per collocate.

Output: sources/processed/collocation/天理_强搭配_KWIC.{md,html}
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collocation_tianli import (BOOKS, FOLDER_LABEL, MIN_O, NODE, WINDOWS,
                                book_tokens, cooc_counts, raw_lines, score,
                                with_logdice)

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(PROJ, "sources", "processed", "collocation")
CAP = 60
SPAN = 40          # max char distance for a close pair
CONTEXT = 36
TOP_LD, TOP_MI = 12, 8


def collocate_list(book):
    lines, freq = book_tokens(book)
    N = sum(freq.values())
    o, n_nodes = cooc_counts(lines, WINDOWS[0])
    T = 2 * WINDOWS[0] * n_nodes
    rows = with_logdice(score(o, freq, N, T), n_nodes)
    seen, words = set(), []
    for r in sorted(rows, key=lambda r: r[5], reverse=True)[:TOP_LD]:
        seen.add(r[0]); words.append((r[0], r[5], r[2]))
    for r in sorted(rows, key=lambda r: r[3], reverse=True)[:TOP_MI]:
        if r[0] not in seen:
            seen.add(r[0]); words.append((r[0], r[5], r[2]))
    return words


def kwic_word(book, w):
    """(rows, total) where rows = (label, fragment) deduped."""
    rows, total, seen = [], 0, set()
    for label, s in raw_lines(book):
        if w not in s or NODE not in s:
            continue
        for mw in re.finditer(w, s):
            for mn in re.finditer(NODE, s):
                if abs(mn.start() - mw.start()) <= SPAN:
                    total += 1
                    a, z = min(mw.start(), mn.start()), max(mw.end(), mn.end())
                    frag = s[max(0, a - CONTEXT): min(len(s), z + CONTEXT)]
                    key = (label, frag[:24])
                    if key not in seen and len(rows) < CAP:
                        seen.add(key)
                        rows.append((label, frag))
                    break
    return rows, total


def hl(frag, w):
    """HTML fragment with 天理 bolded and the collocate marked."""
    esc = html.escape(frag)
    esc = re.sub(NODE, f'<b class="n1">{NODE}</b>', esc)
    esc = re.sub(f"(?<!{NODE}){re.escape(w)}",
                 lambda m: f"<mark>{m.group(0)}</mark>", esc)
    return esc


CSS = """
body { font-family: 'PingFang TC','Songti TC','Noto Serif TC',serif;
       max-width: 980px; margin: 2rem auto; padding: 0 1rem;
       color: #222; background: #faf9f6; line-height: 1.65; }
h1 { font-size: 1.55rem; border-bottom: 3px double #8a7; padding-bottom: .4rem; }
h2 { font-size: 1.25rem; margin-top: 2.4rem; color: #35502b; }
.note { color: #666; font-size: .85rem; }
.kwic { list-style: none; padding-left: 0; }
.kwic li { border-bottom: 1px dashed #ddd6c8; padding: .35rem .1rem; font-size: .95rem; }
.kwic .src { color: #999; font-size: .78rem; margin-right: .6em; white-space: nowrap; }
.kwic mark { background: #f3e3a0; padding: 0 .1em; font-weight: 700; }
.kwic b.n1 { color: #35502b; }
details { margin: 0 0 .8rem; }
summary { cursor: pointer; color: #35502b; font-weight: 600; }
code { background: #eee7d5; padding: 0 .3em; border-radius: 3px; font-size: .85em; }
"""


def main():
    L = ["# 「天理」強搭配 KWIC 例句庫", "",
         "> 統計註：p 值由 G² 按自由度 1 的卡方分佈換算，分級表示（G² > 10.83 即 p < .001）。"
         "入表門檻為共現 ≥3，並非顯著性篩選：在此語料規模下全部入表搭配詞皆已 p < .001，"
         "檢驗不具區分力，故 p 不用於選詞、亦不作為結論依據；G² 與 MI、LogDice 同列，"
         "僅作關聯強度指標，10.83 為參照下限。", "",
         "> 節點「天理」；每詞收齊其與天理 40 字內近距同現的原句片段"
         "（±36 字上下文），每詞至多顯示前 {} 條；強搭配詞取窗口 ±5 的"
         "LogDice 前 12 名與 MI 前 8 名之併集。粗體為天理，高亮為搭配詞。".format(CAP)]
    H = ["<h1>「天理」強搭配 KWIC 例句庫</h1>",
         '<p class="note">節點「天理」；每詞收齊 40 字內近距同現原句片段'
         f"（±36 字上下文，至多前 {CAP} 條）。強搭配詞＝窗口 ±5 的 LogDice 前 {TOP_LD} 名"
         f"與 MI 前 {TOP_MI} 名併集。<b class='n1'>粗體</b>＝天理，"
         "<mark>高亮</mark>＝搭配詞。</p>"]

    for b in BOOKS:
        words = collocate_list(b)
        L += ["", f"## {b}（強搭配 {len(words)} 詞）", ""]
        H.append(f"<section><h2>{html.escape(b)}（強搭配 {len(words)} 詞）</h2>")
        for w, ld, f in words:
            rows, total = kwic_word(b, w)
            if not rows:
                continue
            L += [f"### {w}（LogDice {ld:.2f}｜近距同現 {total} 條，顯示 {len(rows)}）", ""]
            for label, frag in rows:
                md_frag = frag.replace(w, f"【{w}】")
                L.append(f"- `{label}` …{md_frag}…")
            L.append("")
            items = [f"<li><span class='src'>{html.escape(label)}</span>"
                     f"…{hl(frag, w)}…</li>" for label, frag in rows]
            H.append(f"<details><summary>{html.escape(w)}"
                     f"（LogDice {ld:.2f}｜{total} 條，顯示 {len(rows)}）</summary>"
                     f"<ul class='kwic'>" + "".join(items) + "</ul></details>")
        H.append("</section>")

    doc = ('<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">'
           '<meta name="viewport" content="width=device-width,initial-scale=1">'
           "<title>天理強搭配 KWIC</title><style>" + CSS + "</style></head><body>"
           + "".join(H) + "</body></html>")
    os.makedirs(OUT_DIR, exist_ok=True)
    base = os.path.join(OUT_DIR, "天理_强搭配_KWIC")
    with open(base + ".md", "w") as f:
        f.write("\n".join(L))
    with open(base + ".html", "w") as f:
        f.write(doc)
    print("wrote", base + ".md", "and", base + ".html")


if __name__ == "__main__":
    main()
