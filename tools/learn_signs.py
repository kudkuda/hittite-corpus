#!/usr/bin/env python3
"""Derive hittite_corpus/signs.tsv (reading -> cuneiform signs) from TLHdig.

    python3 tools/learn_signs.py data/tlhdig.zip

Every line of the corpus has a transliteration and the same line in cuneiform. The readings of a line are
set against its signs, again and again, until the table no longer changes. Needed only for a new TLHdig.
"""
import collections
import difflib
import multiprocessing as mp
import os
import re
import sys
import zipfile
from html import unescape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from hittite_corpus import build, parse  # noqa: E402
from hittite_corpus.signs import tokens  # noqa: E402

# signs without a code in the corpus's own font -> Unicode
PRIVATE = {"\U00100009": "𒍸", "\U00100000": "𒋛𒁲", "\U00100003": "𒎀", "\U00100004": "𒎃",
           "\U00100005": "𒅛", "\U00100001": "𒎇"}
NOT_READINGS = {"n", "Rasur", "Zeichen", "over", "erasure", "ras", "ca", "×", "anzi"}
_zip = None


class Reader(parse.Reader):
    def __init__(self):
        super().__init__()
        self.cu, self.pairs = "", []

    def start(self, tag, a):
        super().start(tag, a)
        if tag == "lb":
            self.cu = a.get("cu", "")

    def flush(self):
        t = [r for x in self.line if isinstance(x, parse.Word) for r, _, _ in tokens(x.parts) if r]
        c = "".join(c for c in re.sub("<[^>]*>", "", unescape(self.cu))
                    if 0x12000 <= ord(c) <= 0x1254f or ord(c) >= 0x100000)
        if t and c:
            self.pairs.append((t, c))
        super().flush()


def _open(path):
    global _zip
    _zip = zipfile.ZipFile(path)


def _work(name):
    r = Reader()
    h = parse._Lenient(r)
    h.feed(_zip.read(name).decode("utf-8", "replace"))
    h.close()
    r.flush()
    return r.pairs


def best(votes, table, floor):
    for x, c in votes.items():
        s, n = c.most_common(1)[0]
        if n >= floor * sum(c.values()):
            table[x] = s


def first_guess(pairs):
    votes, table = collections.defaultdict(collections.Counter), {}
    for t, c in pairs:
        if len(t) == len(c):
            for x, s in zip(t, c):
                votes[x][s] += 1
    best(votes, table, .5)
    return table


def improve(pairs, table):
    votes, good = collections.defaultdict(collections.Counter), 0
    for t, c in pairs:
        p = [table.get(x, "#") for x in t]
        s = "".join(p)
        if s == c:
            good += 1
            for x, y in zip(t, p):
                votes[x][y] += 1
            continue
        m = [-1] * len(s)                                    # sign predicted -> sign in the line
        for a, b, n in difflib.SequenceMatcher(None, s, c, autojunk=False).get_matching_blocks():
            m[a:a + n] = range(b, b + n)
        spans, pos = [], 0
        for y in p:
            spans.append((pos, pos + len(y)))
            pos += len(y)
        ok = [min(m[a:b]) >= 0 and m[b - 1] - m[a] == b - a - 1 for a, b in spans]
        for i, x in enumerate(t):
            lo = 0 if i == 0 else m[spans[i - 1][1] - 1] + 1 if ok[i - 1] else None
            hi = len(c) if i == len(t) - 1 else m[spans[i + 1][0]] if ok[i + 1] else None
            if ok[i]:
                a, b, alone = m[spans[i][0]], m[spans[i][1] - 1] + 1, True
                if lo is not None and 0 < a - lo <= 3:       # signs left over beside it may be its own
                    votes[x][c[lo:b]] += 1
                    alone = False
                if hi is not None and 0 < hi - b <= 3:
                    votes[x][c[a:hi]] += 1
                    alone = False
                if alone:
                    votes[x][p[i]] += 1
            elif lo is not None and hi is not None and 1 <= hi - lo <= 6:
                votes[x][c[lo:hi]] += 1
    return votes, good


def strict(pairs, table, weak):
    """Readings still in doubt: count only the lines where everything else fits."""
    votes = collections.defaultdict(collections.Counter)
    for t, c in pairs:
        w = [i for i, x in enumerate(t) if x in weak]
        if len(w) == 1:
            a = "".join(table.get(x, "#") for x in t[:w[0]])
            b = "".join(table.get(x, "#") for x in t[w[0] + 1:])
            if c.startswith(a) and c.endswith(b) and len(c) > len(a) + len(b):
                votes[t[w[0]]][c[len(a):len(c) - len(b)]] += 1
    return votes


def main():
    pairs = []
    with mp.Pool(None, _open, (sys.argv[1],)) as pool:
        for r in pool.imap(_work, build.corpus_files(sys.argv[1]), chunksize=24):
            pairs += r
    table = first_guess(pairs)
    for _ in range(8):
        votes, good = improve(pairs, table)
        print(f"{len(pairs):,} lines, reproduced exactly: {100 * good / len(pairs):.1f}%")
        old = dict(table)
        best(votes, table, 0)
        if table == old:
            break
    share = {x: votes[x][s] / sum(votes[x].values()) if votes[x] else 0 for x, s in table.items()}
    weak = {x for x, v in share.items() if v < .95}
    sure = strict(pairs, table, weak)
    for x in weak:
        del table[x]
    best(sure, table, .5)
    count = collections.Counter(x for t, _ in pairs for x in t)
    rows = []
    for x, s in table.items():
        for a, b in PRIVATE.items():
            s = s.replace(a, b)
        if (count[x] >= 2 and x not in NOT_READINGS and (x[0] in "mfdMFD" or not re.fullmatch("[b-zšḫṣṭ]", x.lower().replace("i", "a").replace("e", "a").replace("u", "a"))) and not re.fullmatch(r"\d\d+", x)
                and not re.search("[\U00100000-\U0010ffff]", s)):
            rows.append((x, s, count[x]))
    rows += [("10", "𒌋", count["10"]), ("20", "𒌋𒌋", count["20"]), ("30", "𒌍", count["30"])]
    rows.sort(key=lambda r: (-r[2], r[0]))
    with open(os.path.join(ROOT, "hittite_corpus", "signs.tsv"), "w", encoding="utf-8") as f:
        f.write(f"# reading, signs, number of occurrences; derived from {build.EDITION} (CC BY 4.0) by tools/learn_signs.py\n")
        for r in rows:
            f.write("\t".join(map(str, r)) + "\n")
    print(f"{len(rows):,} readings, {100 * sum(r[2] for r in rows) / sum(count.values()):.2f}% of the text")


if __name__ == "__main__":
    main()
