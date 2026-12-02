#!/usr/bin/env python3
"""Association-measure collocation + KWIC concordance for node 理.

Part 1 (measures): on the jiayan token streams, computes observed/expected
co-occurrence with the standalone token 理 for windows +/-5 and +/-10, and
scores collocates with Mutual Information (MI) and Dunning's log-likelihood
(G2), min observed frequency >= 5. Unlike raw frequency, these separate
genuine attraction from generally-common words (之/也/而...).

Part 2 (KWIC): from the raw punctuated texts, extracts concordance lines for
four patterns: 即理 (definitional), 理也 (predicative), 天理, 之理 - the
direct evidence for what 理 means, with the match highlighted.

Output: sources/processed/collocation/理_关联度量与KWIC.{md,html}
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
SEG = os.path.join(PROJ, "sources", "processed", "jiayan")
RAW = os.path.join(PROJ, "sources", "raw")
OUT_DIR = os.path.join(PROJ, "sources", "processed", "collocation")
WINDOWS = (5, 10)
NODE = "理"
MIN_O = 5
TOP_N = 15
CAP = 50                 # max KWIC rows per (group, book)
CONTEXT = 36             # chars each side in KWIC view
CJK = re.compile(r"[\u4e00-\u9fff]")
COLLATION = re.compile(r"〔校：[^〕]*〕")
BOOKS = ["二程集", "四書章句集註"]

FOLDER_LABEL = {
    "河南程氏遺書": "遺書", "河南程氏外書": "外書", "河南程氏粹言": "粹言",
    "河南程氏文集（四庫本）": "文集", "周易程氏傳": "易傳",
    "河南程氏經說（四庫本）": "經說",
}
KWIC_GROUPS = [
    ("即理（界定式：X即理）", re.compile(r"即理")),
    ("理也（判断句：…理也）", re.compile(r"理也")),
    ("天理（本体概念）", re.compile(r"天理")),
    ("之理（关系式：…之理）", re.compile(r"之理")),
]


def book_tokens(book):
    """All CJK token lists per line, plus global frequency counter."""
    freq = Counter()
    lines = []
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


def measures(book):
    """[(window, [ (word, O, f, MI, G2), ... ])] scored collocates per window."""
    lines, freq = book_tokens(book)
    N = sum(freq.values())
    out = []
    for w in WINDOWS:
        o, n_nodes = cooc_counts(lines, w)
        T = 2 * w * n_nodes
        rows = []
        for word, O in o.items():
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
            rows.append((word, O, f, mi, g2))
        out.append((w, rows, n_nodes, N))
    return out


def md_meas_table(rows, key):
    rows = sorted(rows, key=key, reverse=True)[:TOP_N]
    out = ["| 詞 | 共現 | 全書頻 | MI | G² |", "|---|---|---|---|---|"]
    out += [f"| {w} | {O:,} | {f:,} | {mi:.2f} | {g2:,.0f} |"
            for w, O, f, mi, g2 in rows]
    return "\n".join(out)


def raw_lines(book):
    """Yield (label, line) from the raw punctuated md files."""
    for path, rel in iter_raw_files():
        if not rel.startswith(book + os.sep):
            continue
        parts = rel.split(os.sep)
        if len(parts) == 2:                       # 四書章句集註/xxx.md
            label = parts[1][:-3]
        else:                                     # 二程集/資料夾/卷NN.md
            label = FOLDER_LABEL.get(parts[1], parts[1]) + "·" + parts[2][:-3]
        for ln in body_lines(open(path).read()):
            s = COLLATION.sub("", ln).strip()
            if s and not s.startswith("#"):
                yield label, s


def kwic(book):
    """group -> list of (label, context_html, context_md); totals."""
    result = {}
    for title, pat in KWIC_GROUPS:
        rows, total = [], 0
        for label, s in raw_lines(book):
            for m in pat.finditer(s):
                total += 1
                if len(rows) >= CAP:
                    continue
                a, b = m.start(), m.end()
                frag = s[max(0, a - CONTEXT): min(len(s), b + CONTEXT)]
                md_frag = ("……" if a > CONTEXT else "") + frag + \
                          ("……" if b + CONTEXT < len(s) else "")
                rows.append((label, frag, md_frag))
        result[title] = (rows, total)
    return result


def esc(s):
    return html.escape(s)


CSS = """
body { font-family: 'PingFang TC','Songti TC','Noto Serif TC',serif;
       max-width: 980px; margin: 2rem auto; padding: 0 1rem;
       color: #222; background: #faf9f6; line-height: 1.65; }
h1 { font-size: 1.55rem; border-bottom: 3px double #8a7; padding-bottom: .4rem; }
h2 { font-size: 1.25rem; margin-top: 2.4rem; color: #35502b; }
h3 { font-size: 1.05rem; margin: 1.5rem 0 .3rem; }
.note { color: #666; font-size: .85rem; }
table.ct { border-collapse: collapse; margin: .5rem 0 1.2rem; width: 100%;
           font-size: .92rem; }
table.ct th { text-align: left; color: #555; border-bottom: 1px solid #bbb;
              padding: .2rem .4rem; font-weight: 600; }
td, th { padding: .16rem .4rem; border-bottom: 1px solid #e4e0d8; }
td.n { text-align: right; font-variant-numeric: tabular-nums; color: #444; }
.cols { display: flex; flex-wrap: wrap; gap: 1.6rem; }
.cols > div { flex: 1 1 420px; }
.kwic { list-style: none; padding-left: 0; }
.kwic li { border-bottom: 1px dashed #ddd6c8; padding: .35rem .1rem;
           margin: 0; font-size: .95rem; }
.kwic .src { color: #999; font-size: .78rem; margin-right: .6em; white-space: nowrap; }
.kwic mark { background: #f3e3a0; padding: 0 .1em; font-weight: 700; }
.sum { background: #f0ead9; border: 1px solid #d8cfae; border-radius: 6px;
       padding: .6rem 1rem; display: inline-block; font-size: .92rem; }
code { background: #eee7d5; padding: 0 .3em; border-radius: 3px; font-size: .85em; }
details { margin: 0 0 1rem; }
summary { cursor: pointer; color: #35502b; font-weight: 600; }
"""


def main():
    L = ["# 「理」關聯度量與 KWIC 例句", "",
         "> 語料：甲言 jiayan 分詞（兩書分卷）；節點=獨立成詞的「理」。",
         "> MI=互信息（專屬吸引度），G²=Dunning 對數似然（頻次×吸引度綜合）；"
         "共現 ≥5 次才入表；期望值按 2W×節點數近似，段邊截斷未校正。",
         "> 與頻次表不同，這兩個量會壓低「之/也/而」一類全文常見字，"
         "把真正被「理」吸引的詞頂上來。KWIC 例句出自標點錄排原文。"]
    H = ['<h1>「理」關聯度量與 KWIC 例句</h1>',
         '<p class="note">語料：甲言 jiayan 分詞；節點=獨立成詞的「理」。'
         "MI=互信息，G²=Dunning 對數似然，共現 ≥5；期望按 2W×節點數近似。"
         "與頻次表不同，這兩個量壓低全文常見字（之/也/而），把真正被「理」吸引的詞頂上來。"
         "KWIC 例句出自標點錄排原文。</p>"]

    # ---- measures ----
    for b in BOOKS:
        L += [f"## {b}：關聯度量", ""]
        H.append(f'<section><h2>{esc(b)}：關聯度量</h2>')
        secs = []
        for w, rows, n_nodes, N in measures(b):
            for key, tag in [(lambda r: r[3], "按 MI 排序"),
                             (lambda r: r[4], "按 G² 排序")]:
                L += [f"### 窗口 ±{w} · {tag} Top {TOP_N}", "",
                      f"節點數 {n_nodes:,}／全書詞數 {N:,}", "",
                      md_meas_table(rows, key), ""]
            by_mi = sorted(rows, key=lambda r: r[3], reverse=True)[:TOP_N]
            by_g2 = sorted(rows, key=lambda r: r[4], reverse=True)[:TOP_N]
            secs.append(f"<div><h3>窗口 ±{w}（節點 {n_nodes:,}／全書詞數 {N:,}）</h3>"
                        '<div class="cols"><div><b>按 MI</b>'
                        + html_meas_table(by_mi)
                        + "</div><div><b>按 G²</b>"
                        + html_meas_table(by_g2) + "</div></div></div>")
        H.append('<div class="cols">' + "".join(f"<div>{s}</div>" for s in secs)
                 + "</div></section>")

    # ---- KWIC ----
    L += ["## KWIC 例句（節點上下文，共顯示前 {} 條／組）".format(CAP), ""]
    H.append('<section><h2>KWIC 例句</h2><p class="note">'
             f"每組每書顯示前 {CAP} 條，完整數量見組標題。</p>")
    for b in BOOKS:
        L += [f"### {b}", ""]
        H.append(f"<h3>{esc(b)}</h3>")
        groups = kwic(b)
        for title, (rows, total) in groups.items():
            L += [f"#### {title}（共 {total:,} 條，顯示 {len(rows)}）", ""]
            for label, frag, md_frag in rows:
                L.append(f"- `{label}` {md_frag}")
            L.append("")
            items = []
            for label, frag, _ in rows:
                pat_hit = re.escape(frag)
                shown = esc(frag)
                # highlight the pattern occurrence(s) inside the fragment
                for ptitle, pat in KWIC_GROUPS:
                    if pat.pattern in title or title.startswith(ptitle.split("（")[0]):
                        shown = pat.sub(lambda m: "<mark>" + m.group(0) + "</mark>",
                                        shown)
                        break
                items.append(f'<li><span class="src">{esc(label)}</span>{shown}</li>')
            H.append(f"<details><summary>{esc(title)}（共 {total:,} 條，"
                     f"顯示 {len(rows)}）</summary><ul class='kwic'>"
                     + "".join(items) + "</ul></details>")
    H.append("</section>")

    doc = ('<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">'
           '<meta name="viewport" content="width=device-width,initial-scale=1">'
           "<title>「理」關聯度量與 KWIC</title><style>" + CSS + "</style></head><body>"
           + "".join(H) + "</body></html>")

    os.makedirs(OUT_DIR, exist_ok=True)
    base = os.path.join(OUT_DIR, "理_关联度量与KWIC")
    with open(base + ".md", "w") as f:
        f.write("\n".join(L))
    with open(base + ".html", "w") as f:
        f.write(doc)
    print("wrote", base + ".md", "and", base + ".html")


def html_meas_table(rows):
    out = ('<table class="ct"><thead><tr><th>詞</th><th class="n">共現</th>'
           '<th class="n">全書頻</th><th class="n">MI</th><th class="n">G²</th>'
           "</tr></thead><tbody>")
    out += "".join(f"<tr><td>{esc(w)}</td><td class='n'>{O:,}</td>"
                   f"<td class='n'>{f:,}</td><td class='n'>{mi:.2f}</td>"
                   f"<td class='n'>{g2:,.0f}</td></tr>" for w, O, f, mi, g2 in rows)
    return out + "</tbody></table>"


if __name__ == "__main__":
    main()
