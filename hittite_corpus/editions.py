"""Translations from the online critical editions of the Hethitologie-Portal Mainz (https://hethport.net/).

The editions divide a text into kola, each with its translation, and say on which lines of which tablet the words
of a kolon stand. editions.jsonl, made by tools/learn_editions.py, has these lines in short form; here they are
compared with the words of the corpus, so that each word gets its kolon. The translations are CC BY-SA 4.0.
Editions without a licence are not copied: for them there are only the list of tablets and the address.
"""
import collections
import difflib
import json
import os
import re

from .morph import fold

LICENCE = "CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/"
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "editions.jsonl")
SURE, LIKELY = 0.85, 0.6                  # how similar a line must be: anywhere in the tablet; at the same place

SCHEMA = """
CREATE TABLE editions(id INTEGER PRIMARY KEY, cth TEXT, url TEXT, cite TEXT, lang TEXT);
CREATE TABLE kola(id INTEGER PRIMARY KEY, edition INT, n INT, text TEXT);
CREATE TABLE kola_words(word INT, kolon INT, PRIMARY KEY(word, kolon)) WITHOUT ROWID;
CREATE TABLE edition_links(doc INT, edition INT, PRIMARY KEY(doc, edition)) WITHOUT ROWID;
"""


def key(s):
    """Letters and digits only: what is left of a line when brackets and hyphens are taken away."""
    return re.sub(r"[^a-z0-9]", "", fold(s).lower())


def place(label):
    """Address of a line without the tablet: 'KUB 2.4, Vs. I 3′' and '(Frg. 1) Vs. I 3′' → 'Vs.I3′'"""
    return re.sub(r"\s", "", re.sub(r"^\(Frg\.[^)]*\)|^.*\d\S*, (?=\S)", "", label))


def read(path=FILE):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f][1:]


def align(line, words):
    """line: [[n, key]], words: [(id, key)]. Returns [(word, n)]: each word gets the kolon that most of its letters have."""
    a, owner = "".join(k for _, k in line), [n for n, k in line for _ in k]
    b, at = "".join(k for _, k in words), [w for w, k in words for _ in k]
    votes = collections.defaultdict(collections.Counter)
    for i, j, size in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(size):
            votes[at[j + k]][owner[i + k]] += 1
    out = {w: c.most_common(1)[0][0] for w, c in votes.items()}
    for (w, _), (x, _), (y, _) in zip(words[1:], words, words[2:]):        # a word read differently, in the middle of a kolon
        if w not in out and x in out and out.get(y) == out[x]:
            out[w] = out[x]
    return sorted(out.items())


def ratio(a, b):
    m = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return m.ratio() if m.real_quick_ratio() >= LIKELY and m.quick_ratio() >= LIKELY else 0


def build(db, editions):
    db.executescript(SCHEMA)
    docs = dict(db.execute("SELECT name, id FROM docs"))
    parts = collections.defaultdict(set)                                   # tablets by each of the joined pieces
    for name, d in docs.items():
        for x in re.split(r"\s*\(?\+\)?\s*", name):
            parts[x].add(d)
    for d, label in db.execute("SELECT DISTINCT doc, substr(label, 1, instr(label, ', ') - 1) FROM lines WHERE label LIKE '%, %'"):
        for x in label.split(" + "):
            parts[x].add(d)
    stat = collections.Counter()
    for e in editions:
        eid = db.execute("INSERT INTO editions(cth, url, cite, lang) VALUES(?,?,?,?)",
                         (e["cth"], e["url"], e["cite"], e.get("lang", ""))).lastrowid
        if "kola" not in e:
            found = {d for x in e["tablets"] for d in parts.get(x, ())}
            db.executemany("INSERT OR IGNORE INTO edition_links VALUES(?,?)", [(d, eid) for d in found])
            continue
        ids = {n: db.execute("INSERT INTO kola(edition, n, text) VALUES(?,?,?)", (eid, n, t)).lastrowid for n, t in e["kola"]}
        tablets = collections.defaultdict(list)
        for name, label, line in e["lines"]:
            tablets[name].append((label, line))
        for name, lines in tablets.items():
            own = {docs[name]} if name in docs else {d for x in re.split(r"\s*\(?\+\)?\s*", name) if x for d in parts.get(x, ())}
            ours = collections.defaultdict(list)
            for d in own:
                for lid, label, wid, t in db.execute("""SELECT l.id, l.label, w.id, w.html FROM lines l JOIN words w ON w.line = l.id
                                                        WHERE l.doc = ? ORDER BY w.id""", (d,)):
                    ours[lid, label].append((wid, key(re.sub(r"<[^>]+>", "", t))))
            full = {x: "".join(k for _, k in ws) for x, ws in ours.items()}
            for label, line in lines:
                stat["lines"] += 1
                text = "".join(k for _, k in line)
                scores = [(ratio(text, k), x) for x, k in full.items() if place(x[1]) == place(label)]
                best = max(scores, default=(0, None))
                if best[0] < LIKELY:
                    best = max(((ratio(text, k), x) for x, k in full.items()), default=(0, None)) if len(text) > 12 else (0, None)
                    if best[0] < SURE:
                        continue
                stat["aligned"] += 1
                db.executemany("INSERT OR IGNORE INTO kola_words VALUES(?,?)",
                               [(w, ids[n]) for w, n in align(line, ours[best[1]])])
    return dict(stat)
