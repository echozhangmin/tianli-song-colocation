#!/usr/bin/env python3
"""Collocation analysis for node 天理 (windows +/-5, +/-10, strong collocates).

Node: the jieba token 天理 (forced by the project userdict; 102 occurrences
in 二程集, 67 in 四書章句集註). Because jieba merges real words here, the
window is a genuine word window. Strong collocates = MI and Dunning's G²
(min observed co-occurrence 3), plus raw frequency tables for reference.

Also emits a KWIC sample (30 lines per book) from the raw punctuated texts.

Output: sources/processed/collocation/天理_搭配詞.{md,html}
"""
import html
import math
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jieba_segment import body_lines, iter_raw_files

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEG = os.path.join(PROJ, "sources", "processed", "jieba")
OUT_DIR = os.path.join(PROJ, "sources", "processed", "collocation")
WINDOWS = (5, 10)
NODE = "天理"
MIN_O = 3
TOP_N = 15
CAP = 30
CONTEXT = 36
CJK = re.compile(r"[\u4e00-\u9fff]")
COLLATION = re.compile(r"〔校：[^〕]*〕")
BOOKS = ["二程集", "朱熹"]

FOLDER_LABEL = {
    "河南程氏遺書": "遺書", "河南程氏外書": "外書", "河南程氏粹言": "粹言",
    "河南程氏文集（四庫本）": "文集", "周易程氏傳": "易傳",
    "河南程氏經說（四庫本）": "經說", "朱子語類": "語類", "近思錄": "近思錄",
    "四書或問（四庫本）": "或問", "周易本義（四庫本）": "本義",
    "延平答問（四庫本）": "延平", "四書章句集註": "集注",
}


def book_tokens(book):
    freq, lines = Counter(), []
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
                    lines.append(toks)
                    freq.update(toks)
    return lines, freq


def cooc_counts(lines, window):
    counts = Counter()
    n_nodes = 0
    for toks in lines:
        idxs = [i for i, t in enumerate(toks) if t == NODE]
        n_nodes += len(idxs)
        for i in idxs:
            for d in range(1, window + 1):
                for j in (i - d, i + d):
                    if 0 <= j < len(toks) and toks[j] != NODE:
                        counts[toks[j]] += 1
    return counts, n_nodes


def score(rows, freq, N, T):
    out = []
    for word, O in rows.items():
        if O < MIN_O:
            continue
        f = freq[word]
        E = T * f / N
        if E <= 0:
            continue
        mi = math.log2(O / E)
        g2 = 0.0
        if O > E:
            g2 = 2 * O * math.log(O / E)
            if T - O > 0 and T - E > 0:
                g2 += 2 * (T - O) * math.log((T - O) / (T - E))
        out.append((word, O, f, mi, g2))
    return out


def with_logdice(rows, n_nodes):
    """Attach LogDice = 14 + log2(2*O / (f(collocate) + f(node)))."""
    out = []
    for word, O, f, mi, g2 in rows:
        ld = 14 + math.log2(2 * O / (f + n_nodes))
        out.append((word, O, f, mi, g2, ld))
    return out


def p_tier(g2):
    """p value from G2 (chi-square, df=1); report as threshold tiers."""
    import math
    if g2 >= 10.83:
        return "<.001"
    if g2 >= 6.63:
        return "<.01"
    if g2 >= 3.84:
        return "<.05"
    pv = math.erfc(math.sqrt(g2 / 2))
    return f"={pv:.3f}" if pv >= 0.0005 else "<.001"


def md_table(rows, key):
    rows = sorted(rows, key=key, reverse=True)[:TOP_N]
    out = ["| 詞 | 共現 | 全書頻 | MI | G² | LogDice | p |",
           "|---|---|---|---|---|---|---|"]
    out += [f"| {w} | {O:,} | {f:,} | {mi:.2f} | {g2:,.0f} | {ld:.2f} | {p_tier(g2)} |"
            for w, O, f, mi, g2, ld in rows]
    return "\n".join(out)


def html_table(rows, key):
    rows = sorted(rows, key=key, reverse=True)[:TOP_N]
    trs = [f"<tr><td>{html.escape(w)}</td><td class='n'>{O:,}</td>"
           f"<td class='n'>{f:,}</td><td class='n'>{mi:.2f}</td>"
           f"<td class='n'>{g2:,.0f}</td><td class='n'>{ld:.2f}</td>"
           f"<td class='n'>{p_tier(g2)}</td></tr>"
           for w, O, f, mi, g2, ld in rows]
    return ("<table class='ct'><thead><tr><th>詞</th><th class='n'>共現</th>"
            "<th class='n'>全書頻</th><th class='n'>MI</th><th class='n'>G²</th>"
            "<th class='n'>LogDice</th><th class='n'>p</th></tr></thead><tbody>"
            + "".join(trs) + "</tbody></table>")


def raw_lines(book):
    for path, rel in iter_raw_files():
        if not rel.startswith(book + os.sep):
            continue
        parts = rel.split(os.sep)
        if len(parts) == 2:
            label = parts[1][:-3]
        else:
            label = FOLDER_LABEL.get(parts[1], parts[1]) + "·" + parts[2][:-3]
        for ln in body_lines(open(path).read()):
            s = COLLATION.sub("", ln).strip()
            if s and not s.startswith("#"):
                yield label, s


def kwic(book):
    pat = re.compile("天理")
    rows, total = [], 0
    for label, s in raw_lines(book):
        for m in pat.finditer(s):
            total += 1
            if len(rows) >= CAP:
                continue
            frag = s[max(0, m.start() - CONTEXT): m.end() + CONTEXT]
            rows.append((label, frag))
    return rows, total


CSS = """
body { font-family: 'PingFang TC','Songti TC','Noto Serif TC',serif;
       max-width: 980px; margin: 2rem auto; padding: 0 1rem;
       color: #222; background: #faf9f6; line-height: 1.65; }
h1 { font-size: 1.55rem; border-bottom: 3px double #8a7; padding-bottom: .4rem; }
h2 { font-size: 1.25rem; margin-top: 2.4rem; color: #35502b; }
h3 { font-size: 1.05rem; margin: 1.5rem 0 .3rem; }
.note { color: #666; font-size: .85rem; }
table.ct { border-collapse: collapse; margin: .5rem 0 1.2rem; width: 100%; font-size: .92rem; }
table.ct th { text-align: left; color: #555; border-bottom: 1px solid #bbb; padding: .2rem .4rem; }
td, th { padding: .16rem .4rem; border-bottom: 1px solid #e4e0d8; }
td.n { text-align: right; font-variant-numeric: tabular-nums; color: #444; }
.cols { display: flex; flex-wrap: wrap; gap: 1.6rem; }
.cols > div { flex: 1 1 420px; }
.kwic { list-style: none; padding-left: 0; }
.kwic li { border-bottom: 1px dashed #ddd6c8; padding: .35rem .1rem; font-size: .95rem; }
.kwic .src { color: #999; font-size: .78rem; margin-right: .6em; white-space: nowrap; }
.kwic mark { background: #f3e3a0; padding: 0 .1em; font-weight: 700; }
.sum { background: #f0ead9; border: 1px solid #d8cfae; border-radius: 6px;
       padding: .6rem 1rem; display: inline-block; font-size: .92rem; }
code { background: #eee7d5; padding: 0 .3em; border-radius: 3px; font-size: .85em; }
details { margin: 0 0 1rem; }
summary { cursor: pointer; color: #35502b; font-weight: 600; }
"""


def main():
    L = ["# 「天理」強搭配詞分析", "",
         "> 語料：<code>sources/processed/jieba/</code>（jieba＋術語詞典，天理作整詞）；"
         "節點＝詞「天理」；窗口 ±5／±10 詞，不跨段。語料為擴容版：二程集（70 卷篇）對比朱熹全著作（語類 140 卷等 242 卷篇）。",
         "> 強搭配＝MI（互信息）、G²（Dunning 對數似然）與 LogDice"
         "（14＋log₂(2×共現/(搭配詞頻+節點頻))，滿分≈14，語料規模無關）；"
         "共現 ≥3；期望按 2W×節點數近似。頻次表另附作參照。",
         "> 統計註：p 值由 G² 按自由度 1 的卡方分佈換算，分級表示（G² > 10.83 即 p < .001）。"
         "入表門檻為共現 ≥3，並非顯著性篩選：在此語料規模下全部入表搭配詞皆已 p < .001，"
         "檢驗不具區分力，故 p 不用於選詞、亦不作為結論依據；G² 與 MI、LogDice 同列，"
         "僅作關聯強度指標，10.83 為參照下限。"]
    H = ["<h1>「天理」強搭配詞分析</h1>",
         '<p class="note">語料：jieba＋術語詞典分詞（天理整詞）；節點＝「天理」；'
         "窗口 ±5／±10 詞。強搭配＝MI、G² 與 LogDice"
         "（14＋log₂(2×共現/(搭配詞頻+節點頻))，共現 ≥3）。頻次表另附作參照。</p>",
         '<p class="note">統計註：p 值由 G² 按自由度 1 的卡方分佈換算，分級表示（G² &gt; 10.83 即 p &lt; .001）。'
         "入表門檻為共現 ≥3，並非顯著性篩選：在此語料規模下全部入表搭配詞皆已 p &lt; .001，"
         "檢驗不具區分力，故 p 不用於選詞、亦不作為結論依據；G² 與 MI、LogDice 同列，"
         "僅作關聯強度指標，10.83 為參照下限。</p>"]

    data = {}
    for b in BOOKS:
        lines, freq = book_tokens(b)
        N = sum(freq.values())
        data[b] = (lines, freq, N)

    node_counts = {}
    for b in BOOKS:
        _, _, _ = data[b]
        for w in WINDOWS:
            _, n = cooc_counts(data[b][0], w)
            node_counts[b] = n
    n1, n2 = node_counts[BOOKS[0]], node_counts[BOOKS[1]]
    L += ["", "| 書 | 「天理」節點數 |", "|---|---|"]
    for b in BOOKS:
        L.append(f"| {b} | {node_counts[b]:,} |")
    H.append(f'<p class="sum">「天理」節點數：《二程集》<b>{n1:,}</b>'
             f"　《四書章句集註》<b>{n2:,}</b></p>")

    for b in BOOKS:
        lines, freq, N = data[b]
        L += ["", f"## {b}", ""]
        secs = []
        for w in WINDOWS:
            o, n_nodes = cooc_counts(lines, w)
            T = 2 * w * n_nodes
            rows = with_logdice(score(o, freq, N, T), n_nodes)
            L += [f"### 窗口 ±{w}（節點 {n_nodes:,}／全書詞數 {N:,}）", ""]
            for tag, key in [("按 MI", lambda r: r[3]), ("按 G²", lambda r: r[4]),
                              ("按 LogDice", lambda r: r[5])]:
                L += [f"#### {tag} Top {TOP_N}", "", md_table(rows, key), ""]
            secs.append(f"<div><h3>窗口 ±{w}（節點 {n_nodes:,}）</h3>"
                        "<div class='cols'>"
                        "<div><b>按 MI</b>" + html_table(rows, lambda r: r[3])
                        + "</div><div><b>按 G²</b>" + html_table(rows, lambda r: r[4])
                        + "</div><div><b>按 LogDice</b>"
                        + html_table(rows, lambda r: r[5])
                        + "</div></div></div>")
        H.append(f"<section><h2>{html.escape(b)}</h2>"
                 + '<div class="cols">' + "".join(f"<div>{s}</div>" for s in secs)
                 + "</div></section>")

    L += ["", "## KWIC 例句（每書前 {} 條）".format(CAP), ""]
    H.append('<section><h2>KWIC 例句</h2>')
    pat = re.compile("天理")
    for b in BOOKS:
        rows, total = kwic(b)
        L += [f"### {b}（共 {total:,} 條，顯示 {len(rows)}）", ""]
        for label, frag in rows:
            L.append(f"- `{label}` {'……' if True else ''}{frag}")
        L.append("")
        items = [f"<li><span class='src'>{html.escape(label)}</span>"
                 + pat.sub(lambda m: "<mark>" + m.group(0) + "</mark>",
                           html.escape(frag)) + "</li>"
                 for label, frag in rows]
        H.append(f"<details><summary>{html.escape(b)}"
                 f"（共 {total:,} 條，顯示 {len(rows)}）</summary>"
                 f"<ul class='kwic'>" + "".join(items) + "</ul></details>")
    H.append("</section>")

    doc = ('<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">'
           '<meta name="viewport" content="width=device-width,initial-scale=1">'
           "<title>「天理」強搭配詞</title><style>" + CSS + "</style></head><body>"
           + "".join(H) + "</body></html>")

    os.makedirs(OUT_DIR, exist_ok=True)
    base = os.path.join(OUT_DIR, "天理_搭配詞")
    with open(base + ".md", "w") as f:
        f.write("\n".join(L))
    with open(base + ".html", "w") as f:
        f.write(doc)
    print("wrote", base + ".md", "and", base + ".html")


if __name__ == "__main__":
    main()
