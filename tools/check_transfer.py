#!/usr/bin/env python3
"""How good are the candidates that parse.transfer() gives to words without analysis?

Words that TLHdig does analyse are taken as if it did not: a word gets candidates from the other tablets only
(what its own tablet adds to the table is taken away), and they are compared with what TLHdig has for it.

    python3 tools/check_transfer.py data/tlhdig.zip [every Nth tablet, default 6]
"""
import collections
import multiprocessing as mp
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hittite_corpus import build                                                     # noqa: E402
from hittite_corpus.parse import _spelt, _whole, chain_table, find, foreign, parse, spellings   # noqa: E402


class Others:
    """The table of the build without what one tablet adds to it."""

    def __init__(self, lists, own):
        self.lists, self.own, self.done = lists, own, {}

    def get(self, key, default=()):
        if key not in self.done:
            union = {}
            for cands, n in self.lists.get(key, ()):
                if n > self.own.get((key, cands), 0):
                    for r in cands:
                        union.setdefault((r.lemma, r.gloss, r.tag, r.clitics, r.cltag), r)
            self.done[key] = tuple(union.values())
        return self.done[key] or default

    def __contains__(self, key):
        return bool(self.get(key))

    def __getitem__(self, key):
        return self.get(key)


def main():
    path, step = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 6
    names = build.corpus_files(path)
    seen = collections.Counter()
    with mp.Pool(None, build._open, (path,)) as pool:
        for c in pool.imap_unordered(build._spellings, names, chunksize=24):
            seen.update(c)
    lists = collections.defaultdict(list)
    for (key, cands), n in seen.items():
        lists[key].append((cands, n))
    for v in lists.values():
        v.sort(key=lambda x: (-x[1], -len(x[0])))
    tails = chain_table(build.spelling_table(path, names))
    build._open(path)
    ident = lambda r: (r.lemma, r.tag, r.clitics, r.cltag)                           # noqa: E731
    stat = collections.defaultdict(collections.Counter)
    missed = collections.defaultdict(collections.Counter)
    for name in names[::step]:
        doc, _ = parse(build._zip.read(name))
        table = Others(lists, spellings(doc.stream))
        langs = {x["lang"] for x in doc.stream if isinstance(x, dict)}
        for x, (t, lang, after) in _spelt(doc.stream, True):
            if not x["candidates"]:
                continue
            found, how = find(t, lang, after, table, tails)
            if how == "enclitics":                   # by the first sign of the chain
                base = max((i for i in range(1, len(t.split("-"))) if "-".join(t.split("-")[i:]) in tails
                            and find("-".join(t.split("-")[:i]), lang, after, table)[0]), default=0)
                how += " -" + t.split("-")[base]
            cut = [r for r in found if foreign(r) <= langs] or list(found)
            if os.environ.get("ALL_LANGUAGES"):
                cut = list(found)
            found = cut
            s = stat[(how if found else "nothing") + ("" if _whole(x) else ", damaged")]
            s["words"] += 1
            if not found:
                continue
            ours, theirs = {ident(r) for r in found}, {ident(r) for r in x["candidates"]}
            s["ours"] += len(ours)
            s["theirs"] += len(theirs)
            s["all of TLHdig among ours"] += theirs <= ours
            s["none of TLHdig among ours"] += not theirs & ours
            if x["selected"]:
                chosen = {ident(r) for r in x["readings"]}
                s["selected"] += 1
                s["selected among ours"] += chosen <= ours
                s["selected lemma among ours"] += {r.lemma for r in x["readings"]} <= {r.lemma for r in found}
                if not chosen <= ours:
                    missed[how.split()[0]][t, "; ".join("@".join(c[:2]) + ("+" + c[3] if c[3] else "") for c in sorted(chosen))] += 1
    print(f"{'how found':22}{'words':>8}{'TLHdig cands':>13}{'ours':>7}{'all in':>8}{'none in':>8}{'selected':>9}{'sel. in':>8}{'lemma in':>9}")
    for how, s in sorted(stat.items(), key=lambda x: -x[1]["words"]):
        n, sel = s["words"], s["selected"] or 1
        if how.startswith("nothing"):
            print(f"{how:22}{n:8}")
            continue
        print(f"{how:22}{n:8}{s['theirs'] / n:13.1f}{s['ours'] / n:7.1f}{100 * s['all of TLHdig among ours'] / n:7.1f}%"
              f"{100 * s['none of TLHdig among ours'] / n:7.1f}%{s['selected']:9}{100 * s['selected among ours'] / sel:7.1f}%"
              f"{100 * s['selected lemma among ours'] / sel:8.1f}%")
    for how, c in missed.items():
        print(f"\n{how}: the selected analysis is not among ours, {sum(c.values())} words")
        print("  " + " | ".join(f"{t} = {a} ×{n}" for (t, a), n in c.most_common(14)))


if __name__ == "__main__":
    main()
