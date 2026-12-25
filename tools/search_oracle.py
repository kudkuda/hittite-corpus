"""What a query must find, computed in plain Python from the tables of the database, without the SQL of search.py.

It is slow, about 7 s for a query, and takes 1 GB of memory. tools/search_fuzz.py compares the search with it."""
import bisect
import collections
import re
import sqlite3
import sys

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from hittite_corpus import clitics  # noqa: E402
from hittite_corpus.morph import fold, form_query, lemma_keys, loose, spelling  # noqa: E402
from hittite_corpus.parse import SIGNS  # noqa: E402

DB = ROOT + "/data/corpus.sqlite"


def glob(pat):
    """* any text, ? one character, the rest literally"""
    return re.compile("".join(".*" if c == "*" else "." if c == "?" else re.escape(c) for c in pat) + r"\Z", re.S)


class Oracle:
    def __init__(self, path=DB):
        db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        db.row_factory = sqlite3.Row
        self.words = {r["id"]: r for r in db.execute(
            "SELECT id, doc, line, clause, clause2, para, lang, form, translit, restored, selected, nread, place, place2,"
            " script, plene, cu, cu_kept, same FROM words")}
        self.ids = sorted(self.words)
        self.readings = {r["id"]: r for r in db.execute("SELECT * FROM readings")}
        self.links = collections.defaultdict(list)
        for r, w in db.execute("SELECT reading, word FROM links"):
            self.links[w].append(r)
        self.keys = collections.defaultdict(set)
        for k, r in db.execute("SELECT key, reading FROM lemma_keys"):
            self.keys[r].add(k)
        self.feats = collections.defaultdict(set)
        for f, r in db.execute("SELECT feat, reading FROM feats"):
            self.feats[r].add(f)
        self.logo = collections.defaultdict(list)
        for w, kind, text in db.execute("SELECT k.word, g.kind, g.text FROM logogram_links k JOIN logograms g ON g.id = k.logogram"):
            self.logo[w].append((kind, text))
        self.docs = {r["id"]: r for r in db.execute("SELECT * FROM docs")}
        self.kola = {r[0] for r in db.execute("SELECT DISTINCT word FROM kola_words")}
        self.same = {i: w["same"] for i, w in self.words.items() if w["same"] is not None}
        db.close()

    # ---------------------------------------------------------------- text fields
    @staticmethod
    def text_match(value, text):
        """Diacritics optional unless typed; capitals count if typed."""
        value = value.strip()
        v = fold(value)
        t = fold(text)
        if v == v.lower():
            t = t.lower()
        if not glob(v).match(t):
            return False
        s = spelling(value)
        if s == fold(s):
            return True
        t2 = spelling(text)
        if s == s.lower():
            t2 = t2.lower()
        return bool(glob(s).match(t2))

    def reading_ok(self, rid, t):
        r = self.readings[rid]
        lemma = (t.get("lemma") or "").strip()
        if lemma:
            keys = sorted(lemma_keys(lemma)) if re.search(r"[/,()]", lemma) else []
            for key in keys or [lemma.replace("=", "").strip().strip("-")]:
                v = fold(key.strip())
                ks = self.keys[rid]
                if v == v.lower():
                    ks = {k.lower() for k in ks}
                g = glob(v)
                if not any(g.match(k) for k in ks):
                    return False
        gloss = (t.get("gloss") or "").strip()
        if gloss:
            g = fold(gloss).lower()
            if not glob("*" + g + "*").match((r["gloss_k"] or "").lower()):
                return False
        tag = (t.get("tag") or "").strip()
        if tag and not glob(tag).match(r["tag"]):
            return False
        for item in t.get("feats") or []:
            group = item if isinstance(item, list) else [item]
            if group and not (set(group) & self.feats[rid]):
                return False
        q = t.get("clitics") or {}
        slots = [frozenset(x) for x in q.get("slots") or [] if x]
        if slots:
            if "clitic:ANY" not in self.feats[rid]:
                return False
            mode = q.get("mode") or "order"
            if not any(clitics.fits(c, slots, mode) for c in clitics.chains(r["tag"], r["cltag"])):
                return False
        return True

    @staticmethod
    def has_reading_cond(t):
        q = t.get("clitics") or {}
        return bool((t.get("lemma") or "").strip() or (t.get("gloss") or "").strip() or (t.get("tag") or "").strip()
                    or any(x for x in t.get("feats") or []) or [x for x in q.get("slots") or [] if x])

    def word_ok(self, w, t, restore):
        i = w["id"]
        form = (t.get("form") or "").strip()
        if form:
            if t.get("loose"):
                v = fold(loose(form).strip())
                k = loose(w["form"])
                if v == v.lower():
                    k = k.lower()
                if not glob(v).match(k):
                    return False
            elif not any(self.text_match(v, w["form"]) for v in {form, form_query(form)}):
                return False
        tr = (t.get("translit") or "").strip()
        if tr and not self.text_match(tr, w["translit"]):
            return False
        if t.get("plene"):
            mask = 0
            for p in t["plene"]:
                mask |= {"any": 15, "first": 1, "middle": 2, "last": 4}[p]
            if not w["plene"] & mask:
                return False
        logo = self.logo.get(i, ())
        if t.get("det"):
            dets = {x for k, x in logo if k == "d"}
            if not dets or ("ANY" not in t["det"] and not dets & set(t["det"])):
                return False
        alts = SIGNS.resolve(str(t.get("sign") or "").strip()) if str(t.get("sign") or "").strip() else []
        if alts:
            cu = (w["cu_kept"] if w["cu_kept"] is not None else w["cu"]) if t.get("kept") else w["cu"]
            if not any(a in (cu or "") for a in alts):
                return False
        for field, kind, bit in (("akk", "a", 2), ("sum", "s", 1)):
            v = (t.get(field) or "").strip()
            if v == "*":
                if not w["script"] & bit:
                    return False
            elif v:
                v = v.lower().replace("+", "-")
                if not any(self.text_match(v, x.replace("+", "-")) for k, x in logo if k == kind):     # A+NA is A-NA
                    return False
        if t.get("place"):
            if not w["place2" if restore else "place"] & {"first": 1, "last": 2, "middle": 4}[t["place"]]:
                return False
        scripts = t.get("script") or []
        scripts = [scripts] if isinstance(scripts, str) else scripts
        if scripts:
            s = w["script"]
            ok = {"any": s & 3, "full": s in (1, 2, 3), "part": s & 3 and s & 4, "sum": s & 1, "akk": s & 2, "syll": s == 4}
            if not any(ok[x] for x in scripts):
                return False
        for field, kind in (("prep", "p"), ("poss", "x")):
            chosen = t.get(field) or []
            chosen = [chosen] if isinstance(chosen, str) else chosen
            if chosen:
                have = {x for k, x in logo if k == kind}
                if not have or ("ANY" not in chosen and not have & set(chosen)):
                    return False
        return True

    def term(self, t, restore):
        """{word: level}"""
        out = {}
        rc = self.has_reading_cond(t)
        cache = {}
        for i in self.ids:
            w = self.words[i]
            if rc and not self.links.get(i):
                continue
            if not self.word_ok(w, t, restore):
                continue
            if rc:
                m = 0
                for r in self.links[i]:
                    if r not in cache:
                        cache[r] = self.reading_ok(r, t)
                    m += cache[r]
                if not m:
                    continue
                out[i] = (1 if m == w["nread"] else 2) + (0 if w["selected"] else 2)
            else:
                out[i] = 1
        return out

    def doc_ok(self, q):
        cond = []
        genres = [g for g in q.get("genres") or []]
        ranges = []
        if str(q.get("cth") or "").strip():
            for part in re.split(r"[,;\s]+", str(q["cth"]).strip()):
                a, _, b = part.replace("–", "-").partition("-")
                ranges.append((int(a), int(b or a)))
        names = [p.strip() for p in re.split(r"[,;]+", q.get("doc") or "") if p.strip()]
        if not genres and not ranges and not names:
            return None
        ok = set()
        for d in self.docs.values():
            if genres and d["genre"] not in genres:
                continue
            if ranges and not any(d["cth"] is not None and a <= d["cth"] <= b for a, b in ranges):
                continue
            if names and not any(tablet_match(n, d["name"]) for n in names):
                continue
            ok.add(d["id"])
        return ok

    def hits(self, q):
        terms = q["terms"]
        restore = bool(q.get("restore"))
        unit = {"clause": "clause2" if restore else "clause", "line": "line", "para": "para", "doc": "doc"}.get(q.get("unit"), "line")
        H = [self.term(t, restore) for t in terms]
        S = [sorted(h) for h in H]
        docs = self.doc_ok(q)
        W = self.words

        def admitted(i):
            w = W[i]
            if q.get("lang") and w["lang"] != q["lang"]:
                return False
            if q.get("attested") and w["restored"] >= 2:
                return False
            return True

        rows = []

        def extend(chain):
            k = len(chain)
            if k == len(terms):
                lvl = max(H[j][x] for j, x in enumerate(chain))
                rows.append((lvl, *chain))
                return
            t = terms[k]
            lo, hi = int(t.get("min") or 1), int(t.get("max") or 1)
            p = chain[-1]
            pw = W[p]
            if q.get("anyorder"):
                a, b = p - hi, p + hi
            else:
                a, b = p + lo, p + hi
            s = S[k]
            for x in s[bisect.bisect_left(s, a):bisect.bisect_right(s, b)]:
                if q.get("anyorder") and abs(x - p) < lo:
                    continue
                w = W[x]
                if w["doc"] != pw["doc"] or w[unit] is None or w[unit] != pw[unit]:
                    continue
                if not admitted(x):
                    continue
                if q.get("anyorder") and any(x == y for y in chain[:-1]):
                    continue
                extend(chain + (x,))

        for x in S[0]:
            if docs is not None and W[x]["doc"] not in docs:
                continue
            if not admitted(x):
                continue
            if q.get("translated") and x not in self.kola:
                continue
            extend((x,))
        rows.sort(key=lambda r: r[1])        # stable: by first word
        if q.get("anyorder") and len(terms) > 1:
            best = {}
            for r in rows:
                k = tuple(sorted(r[1:]))
                if k not in best or r[0] < best[k][0]:
                    best[k] = r
            rows = [r for r in rows if best[tuple(sorted(r[1:]))] is r]
        same = self.same
        best = {}
        for r in rows:
            k = tuple(same.get(i, i) for i in r[1:])
            if k not in best or (r[0], r[1:] != k) < (best[k][0], best[k][1:] != k):
                best[k] = r
        if len(best) < len(rows):
            rows = [r for r in rows if best[tuple(same.get(i, i) for i in r[1:])] is r]
        return rows


def tablet_match(query, name):
    """KUB 1.1 finds KUB 1.1 and KUB 1.1+, not KUB 1.13, KUB 41.1; Bo 69 not KBo 69.1; a volume finds its tablets;
    the space after the series is optional; * ? wildcards."""
    q = fold(query).lower()
    n = fold(name).lower()
    q = re.sub(r"(?<=[^\W\d_])(?=\d)", " ", q)
    pat = r"\s*".join(re.escape(w).replace(r"\*", ".*").replace(r"\?", ".") for w in q.split())
    return bool(re.search(r"(?<![a-z0-9])(?:" + pat + r")(?![a-z0-9])", n, re.S))
