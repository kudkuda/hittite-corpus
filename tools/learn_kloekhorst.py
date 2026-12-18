#!/usr/bin/env python3
"""Make hittite_corpus/kloekhorst.tsv: on which page of Alwin Kloekhorst's "The Hittite Inherited Lexicon"
(thesis, Leiden 2007, https://hdl.handle.net/1887/11996) a word is treated.

    python3 tools/learn_kloekhorst.py FILE.pdf        (needs PyMuPDF: pip install pymupdf)

Only headwords, derivatives and page numbers are taken. The fonts of the PDF have their own encoding
(h is a, ü is n), and the letters with a macron are missing from the text: they are told by the width of the hole.
"""
import collections
import os
import re
import statistics
import sys

import pymupdf

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = dict(zip("hüãxêçràvyâÇôqt2\x11\x12\x16\x18\x03\xa0 ©Óª\x9d", "anškuterilpmzdg=()-/   ḫwyā")) 
FONT.update({"\x13": "*", "§": "ḫ", "Ñ": "w", "¨": "y"})
WIDTH = {"ā": 5.05, "ē": 4.45, "ī": 2.8, "ū": 5.6}
MARGIN = 45.4
FIRST = 195                                              # the letter A; before it is the historical grammar


def bold(font):
    return "Vet" in font or "BoldItalic" in font


def lines(page):
    """Lines of text: [(baseline, [(x0, x1, font, size, char)])]"""
    chars = [(s["origin"][1], c["bbox"][0], c["bbox"][2], s["font"], s["size"], c["c"])
             for b in page.get_text("rawdict")["blocks"] for ln in b.get("lines", []) for s in ln["spans"]
             if s["size"] > 2 for c in s["chars"]]
    solid = [c[0] for c in chars if not c[5].isspace() and c[5] != "\x03"]
    out = []
    for c in sorted(chars):
        if c[0] > 570:
            continue
        if out and c[0] - out[-1][0] < 5:
            out[-1][1].append(c[1:])
        else:
            out.append((c[0], [c[1:]]))
    return [(y, sorted(cs)) for y, cs in out if any(y <= z < y + 5 for z in solid)]


def space(line):
    """By how much the spaces of a justified line are wider than usual."""
    return statistics.median([b[0] - a[1] for a, b in zip(line, line[1:]) if a[4].isspace()] or [0])


def decode(run, line, left=None):
    """Text of a run of italic characters; a hole in it is a letter with a macron."""
    s, at, wide = "", left, space(line)
    for x0, x1, font, _, c in run:
        hole = x0 - at if at is not None else 0
        if s.endswith(" "):
            hole -= wide
        if 2.2 < hole < 6.3 and not s.endswith("-"):
            s += min(WIDTH, key=lambda k: abs(WIDTH[k] - hole))
        elif 6.8 < hole < 7.7:
            s += "īē"
        s += FONT.get(c, "{" + c + "}")
        at = x1
    return re.sub(r"\s+", " ", s).strip(" ,")


def runs(line):
    """Split a line into bold and other runs."""
    out = []
    for c in line:
        k = bold(c[2])
        if c[4].isspace() or c[4] == "\x03":
            k = out[-1][0] if out else k
        if out and out[-1][0] == k:
            out[-1][1].append(c)
        else:
            out.append((k, [c]))
    return out


def start(line, rs, i):
    """Where the i-th run should begin if no letter is missing before it."""
    if i == 0:
        return MARGIN if rs[0][1][0][0] < MARGIN + 6.5 else None
    last = rs[i - 1][1][-1]
    return last[1] + (space(line) if last[4].isspace() else 0)


def plain(run):
    return "".join(c[4] for c in run)


def entries(path):
    """[(page, kind, word, text after it, word referred to)]; kind: H headword, D derivative."""
    doc, out, state, started = pymupdf.open(path), [], "", False
    for n in range(FIRST - 1, doc.page_count):
        before = None
        for y, line in lines(doc[n]):
            rs = runs(line)
            gap, before = before is None or y - before > 17, y
            for i, (b, run) in enumerate(rs):
                text = plain(run)
                if not b:
                    if "Derivatives" in text:
                        state = "D"
                    elif re.search(r"cognates|PIE|See ", text):
                        state = ""
                    continue
                det = plain(rs[0][1]).strip() if i == 1 else ""
                after = plain(rs[i + 1][1]) if i + 1 < len(rs) else ""
                head = gap and (i == 0 or i == 1 and re.fullmatch(r"[()A-ZÀ-ÝŠ.,₄\d\W]{1,12}", det))
                word = decode(run, line, start(line, rs, i))
                if not re.search(r"[a-zšḫāēīū]", word) or "{" in word and len(word) < 4:
                    continue
                if head:
                    see = re.match(r"\s*:? ?(?:\(.*?\) ?)?(?:‘.*?’)?:? ?see (?:at |under )?", after)
                    target = ""
                    if see:
                        target = decode([c for c in line if c[0] > run[-1][0] and ("Cursief" in c[2] or "Italic" in c[2])], line)
                    out.append((n + 1, "H", word, after[:70], target))
                    state = ""
                elif state == "D":
                    out.append((n + 1, "D", word, after[:70], ""))
    return out


def index(rows):
    """Lines of the index: [(page, words, part of speech)]"""
    def keys(word):
        return {loose(v) for part in word.split(" / ") for v in variants(part) if not part.startswith(("-", "="))}

    where = collections.defaultdict(list)
    for page, kind, word, after, target in rows:
        if kind == "H" and not target:
            for k in keys(word):
                where[k].append(page)
    out = {}
    for page, _, word, after, target in rows:
        word = re.sub(r"\s*/ | /\s*|(?<=-)/", " / ", word.strip("{)} *")).replace("*", "").strip(" /")
        if re.search(r"[{}]|^[-=)(]|^.?$", word):
            continue
        pos = re.match(r"\s*\((I+[a-d]|.*?(?:c\.|n\.|adj|adv|gender|postpos|prev|pron))", after)
        pos = "" if not pos else "v" if pos[1].startswith("I") else "n" if re.search(r"[cn]\.$|adj|gender", pos[1]) else ""
        if target:                                        # kur-: see kuer-
            pages = [p for part in target.split(" / ") for k in keys(part) for p in where.get(k, ())]
            page = min(pages, key=lambda p: abs(p - page)) if len(set(pages)) == 1 else page
        out.setdefault((page, word), pos)
    return [(page, word, pos) for (page, word), pos in sorted(out.items())]


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    from hittite_corpus.dictionary import variants
    from hittite_corpus.morph import loose

    found = index(entries(sys.argv[1]))
    with open(os.path.join(HERE, "hittite_corpus", "kloekhorst.tsv"), "w", encoding="utf-8") as f:
        f.write("# Pages of A. Kloekhorst, The Hittite Inherited Lexicon (thesis, Leiden 2007), https://hdl.handle.net/1887/11996\n"
                "# page, word, v(erb) or n(oun); made by tools/learn_kloekhorst.py\n")
        for row in found:
            f.write("\t".join(map(str, row)) + "\n")
    print(len(found), "words")
