#!/usr/bin/env python3
"""Segment the song_history raw texts with jiayan (甲言, classical Chinese NLP).

Uses jiayan's unsupervised WordNgramTokenizer (no external model needed; the
stronger CharHMMTokenizer requires jiayan.klm from the author's Baidu pan
download - drop that file into code/ and this can be switched).

Writes space-separated token streams to sources/processed/jiayan/, mirroring
the raw per-juan structure (same selection rules as jieba_segment.py).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jieba_segment import body_lines, iter_raw_files
from jiayan import WordNgramTokenizer

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(PROJ, "sources", "processed", "jiayan")


def main():
    tok = WordNgramTokenizer()
    n = 0
    for path, rel in iter_raw_files():
        out_lines = []
        for ln in body_lines(open(path).read()):
            ln = __import__("re").sub(r"〔校：[^〕]*〕", "", ln)
            s = ln.strip()
            if not s:
                out_lines.append("")
            elif s.startswith("#"):
                out_lines.append(s)
            else:
                out_lines.append(" ".join(t for t in tok.tokenize(s) if t.strip()))
        dest = os.path.join(OUT, rel[:-3] + ".txt")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w") as f:
            f.write("\n".join(out_lines).strip() + "\n")
        n += 1
        print("segmented", rel, flush=True)
    print(n, "files")


if __name__ == "__main__":
    main()
