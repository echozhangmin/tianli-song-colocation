#!/usr/bin/env python3
"""Segment the song_history raw texts with jieba.

Reads sources/raw/**​/*.md (per-juan files; skips READMEs and the two 合訂本
files to avoid double counting), writes space-separated token streams to
sources/processed/jieba/ with the same structure, and generates a frequency
report sources/processed/jieba/詞頻統計.md.

jieba is built for modern (simplified) Chinese; for these traditional
classical texts it is only a baseline. Domain recall is boosted by
code/jieba_userdict.txt (edit that file to extend).
"""
import os
import re
import sys
from collections import Counter

import jieba

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(PROJ, "sources", "raw")
OUT = os.path.join(PROJ, "sources", "processed", "jieba")

SKIP_BASENAMES = {"README.md", "四書章句集註.md", "二程集.md"}
KEY_CONCEPTS = [
    "天理", "人欲", "格物", "致知", "誠意", "正心", "脩身", "修身",
    "太極", "陰陽", "中和", "中庸", "明德", "氣質", "義理", "體用",
    "工夫", "涵養", "居敬", "窮理", "盡性", "性命", "性情", "動靜",
    "君子", "小人", "聖人", "聖賢", "萬物", "天道", "天命", "仁義禮智",
]
KEY_CHARS = ["理", "氣", "性", "道", "心", "仁", "敬", "靜", "誠", "中"]

CJK = re.compile(r"[\u4e00-\u9fff]")
COLLATION = re.compile(r"〔校：[^〕]*〕")


def iter_raw_files():
    for root, _, files in os.walk(RAW):
        for fn in sorted(files):
            if not fn.endswith(".md") or fn in SKIP_BASENAMES:
                continue
            path = os.path.join(root, fn)
            rel = os.path.relpath(path, RAW)
            yield path, rel


def body_lines(md_text):
    """Drop the provenance header (everything up to the first --- line)."""
    lines = md_text.split("\n")
    for i, ln in enumerate(lines):
        if ln.strip() == "---":
            return lines[i + 1:]
    return lines


def segment_file(path):
    out_lines = []
    for ln in body_lines(open(path).read()):
        ln = COLLATION.sub("", ln)
        s = ln.strip()
        if not s:
            out_lines.append("")
        elif s.startswith("#"):
            out_lines.append(s)
        else:
            out_lines.append(" ".join(t for t in jieba.lcut(s) if t.strip()))
    return "\n".join(out_lines).strip() + "\n"


def main():
    jieba.load_userdict(os.path.join(PROJ, "code", "jieba_userdict.txt"))
    book_tokens = {}   # book -> Counter (CJK tokens, any length)
    book_total = {}    # book -> total token count (all tokens)
    book_files = {}    # book -> file count
    book_text = {}     # book -> de-spaced text, for substring concept counts
    n_files = 0

    for path, rel in iter_raw_files():
        seg = segment_file(path)
        dest = os.path.join(OUT, rel[:-3] + ".txt")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w") as f:
            f.write(seg)
        n_files += 1

        book = rel.split(os.sep)[0]
        tokens = [t for t in seg.split() if t.strip()]
        cjk_tokens = [t for t in tokens if CJK.search(t)]
        cnt = book_tokens.setdefault(book, Counter())
        cnt.update(cjk_tokens)
        book_total[book] = book_total.get(book, 0) + len(tokens)
        book_files[book] = book_files.get(book, 0) + 1
        book_text[book] = book_text.get(book, "") + seg.replace(" ", "").replace("\n", "")
        print("segmented", rel, flush=True)

    # ---- report ----
    lines = ["# 詞頻統計（jieba 基線）", ""]
    lines.append("> 分詞器：jieba 0.42 + 自建理學術語詞典 `code/jieba_userdict.txt`；"
                 "文言/繁體召回有限，本表僅作基線統計。詞頻僅計漢字詞；"
                 "單字詞統計受分詞合併影響，僅反映未被併入多字詞的出現次數。")
    lines.append("")
    lines.append("| 書 | 文件數 | 總詞數（含標點）| 漢字詞種數 |")
    lines.append("|---|---|---|---|")
    for book in sorted(book_tokens):
        lines.append(f"| {book} | {book_files[book]} | "
                     f"{book_total.get(book, 0):,} | {len(book_tokens[book]):,} |")
    lines.append("")

    for book in sorted(book_tokens, reverse=True):
        lines.append(f"## {book} 高頻詞 Top 100（≥2 字）")
        lines.append("")
        lines.append("| 詞 | 頻次 |")
        lines.append("|---|---|")
        top = [(w, c) for w, c in book_tokens[book].most_common(500) if len(w) >= 2][:100]
        for w, c in top:
            lines.append(f"| {w} | {c:,} |")
        lines.append("")

    lines.append("## 核心概念詞頻對照")
    lines.append("")
    lines.append("> 按去空格後字串出現次數統計（不受分詞切分影響，含嵌套：如「格物」"
                 "亦計入「格物致知」）；單字行為該字總出現次數。")
    lines.append("")
    books = sorted(book_tokens)
    lines.append("| 詞 | " + " | ".join(books) + " |")
    lines.append("|---|" + "---|" * len(books))
    for w in KEY_CONCEPTS:
        lines.append(f"| {w} | " +
                     " | ".join(f"{book_text[b].count(w):,}" for b in books) + " |")
    for ch in KEY_CHARS:
        lines.append(f"| {ch}（字頻） | " +
                     " | ".join(f"{book_text[b].count(ch):,}" for b in books) + " |")
    lines.append("")

    report = os.path.join(OUT, "詞頻統計.md")
    with open(report, "w") as f:
        f.write("\n".join(lines))
    print("\nwrote", report)
    print("files:", n_files)


if __name__ == "__main__":
    sys.exit(main())
