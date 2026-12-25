"""Random queries made of the words of the corpus: is the answer of the search what tools/search_oracle.py finds
by going through all the words, and do the page of hits, the frequencies and the CSV agree with the list of hits?

    python3 tools/search_fuzz.py SEED N [WORDS]     N queries, of WORDS words each if given; needs the database

Prints DIFF or INCONSISTENT with the query for every disagreement, and the slowest queries at the end. Known
disagreements that are no mistakes: a sign the table does not know and the lemma "=" are refused by the search."""
import json
import random
import sys
import time

from search_oracle import DB, Oracle, fold
from hittite_corpus.search import Corpus, QueryError

seed, n = int(sys.argv[1]), int(sys.argv[2])
rnd = random.Random(seed)
t0 = time.time()
O = Oracle()
C = Corpus(DB)
print(f"oracle loaded in {time.time() - t0:.0f} s", flush=True)
IDS = O.ids
DETS = sorted({x for v in O.logo.values() for k, x in v if k == "d"})
PREPS = sorted({x for v in O.logo.values() for k, x in v if k == "p"})
POSS = sorted({x for v in O.logo.values() for k, x in v if k == "x"})
CLKINDS = ["ANY", "WACK", "PPRO", "PPRO:ACC", "PPRO:NOM", "PPRO:DAT", "OBP", "OBPk", "OBPs", "QUOT", "REFL", "CNJctr",
           "CNJadd", "POSS", "PPRO:3SG.C.ACC", "PPRO:3SG.DAT", "IRR", "FOC", "POSS:3SG"]
GENRES = sorted({d["genre"] for d in O.docs.values()})
LANGS = ["Hit", "Akk", "Hur", "Hat", "Luw", "Pal", "Sum"]


def word():
    return O.words[rnd.choice(IDS)]


def wild(s, p=0.5):
    """spoil a text: wildcards, lost diacritics"""
    if not s or rnd.random() > p:
        return s
    k = rnd.random()
    if k < 0.3 and len(s) > 2:
        i = rnd.randrange(1, len(s))
        return s[:i] + "*"
    if k < 0.5 and len(s) > 2:
        i = rnd.randrange(1, len(s))
        return "*" + s[i:]
    if k < 0.65 and len(s) > 1:
        i = rnd.randrange(len(s))
        return s[:i] + "?" + s[i + 1:]
    if k < 0.85:
        return fold(s)
    if k < 0.93:
        return fold(s).lower()
    if len(s) > 3:
        i, j = sorted(rnd.sample(range(len(s)), 2))
        return s[:i] + "*" + s[j:]
    return s


def term(first):
    t = {}
    w = word()
    while not w["form"].strip() or (rnd.random() < 0.7 and not O.links.get(w["id"])):
        w = word()
    rs = O.links.get(w["id"], [])
    r = O.readings[rnd.choice(rs)] if rs else None
    logo = O.logo.get(w["id"], [])
    opts = ["form", "translit", "lemma", "feats", "tag", "plene", "det", "sum", "akk", "place", "script", "prep", "poss",
            "clitics", "sign", "gloss", "loose", "feats2"]
    weights = [5, 4, 6, 6, 2, 2, 2, 2, 1, 2, 2, 1, 1, 3, 2, 1, 2, 2]
    k = rnd.choice([1, 1, 1, 2, 2, 3])
    for o in set(rnd.choices(opts, weights, k=k)):
        if o == "form":
            t["form"] = wild(w["form"])
        elif o == "loose":
            t["form"] = wild(w["form"], 0.3)
            t["loose"] = True
        elif o == "translit":
            t["translit"] = wild(w["translit"])
        elif o == "lemma" and r:
            lem = r["lemma"]
            t["lemma"] = rnd.choice([lem, lem, fold(lem), lem.replace("=", ""), wild(lem.replace("=", "").strip("-")),
                                     lem.split("/")[0], fold(lem).lower()])
        elif o == "gloss" and r and r["gloss"]:
            t["gloss"] = rnd.choice([r["gloss"], r["gloss"][:4], wild(r["gloss"])])
        elif o in ("feats", "feats2") and r:
            fs = sorted(f for f in O.feats[r["id"]] if not f.startswith("clitic:"))
            if fs:
                k2 = rnd.randint(1, min(3, len(fs)))
                t.setdefault("feats", [])
                for f in rnd.sample(fs, k2):
                    if rnd.random() < 0.3:
                        other = rnd.choice(["case:NOM", "case:ACC", "tense:PST", "number:PL", "pos:V", "pos:N", "person:1"])
                        t["feats"].append([f, other])
                    else:
                        t["feats"].append(rnd.choice([[f], f]))
        elif o == "tag" and r and r["tag"]:
            t["tag"] = wild(r["tag"], 0.6)
        elif o == "plene":
            t["plene"] = rnd.sample(["any", "first", "middle", "last"], rnd.randint(1, 2))
        elif o == "det":
            have = [x for k3, x in logo if k3 == "d"]
            t["det"] = rnd.choice([["ANY"], have or [rnd.choice(DETS)], rnd.sample(DETS, 2)])
        elif o in ("sum", "akk"):
            have = [x for k3, x in logo if k3 == o[0]]
            if have:
                x = rnd.choice(have)
                t[o] = rnd.choice([x, wild(x, 1), "*", fold(x), x.lower()])
            else:
                t[o] = "*"
        elif o == "place":
            t["place"] = rnd.choice(["first", "last", "middle"])
        elif o == "script":
            t["script"] = rnd.choice([["any"], ["full"], ["part"], ["sum"], ["akk"], ["syll"], ["full", "part"], "akk", ["syll", "sum"]])
        elif o == "prep":
            t["prep"] = rnd.choice([["ANY"], rnd.sample(PREPS, rnd.randint(1, 2)), rnd.choice(PREPS)])
        elif o == "poss":
            t["poss"] = rnd.choice([["ANY"], rnd.sample(POSS, rnd.randint(1, 2))])
        elif o == "clitics":
            m = rnd.choice(["order", "adjacent", "whole", "any"])
            t["clitics"] = {"slots": [rnd.sample(CLKINDS, rnd.randint(1, 2)) for _ in range(rnd.choice([1, 1, 2, 3]))], "mode": m}
        elif o == "sign" and w["translit"]:
            parts = [p for p in w["translit"].replace(".", "-").split("-") if p and " " not in p]
            if parts:
                i = rnd.randrange(len(parts))
                t["sign"] = rnd.choice([parts[i], "-".join(parts[i:i + 2]), parts[i].lower()])
                if w["cu"] and rnd.random() < 0.3:
                    t["sign"] = rnd.choice(w["cu"])
                t["kept"] = rnd.random() < 0.3
    if not first:
        lo = rnd.choice([1, 1, 1, 2, 3])
        t["min"], t["max"] = lo, lo + rnd.choice([0, 0, 1, 2, 5, 20])
    return t


def neighbours(k):
    """terms taken from words that really stand together, so that chains find something"""
    while True:
        i = rnd.choice(IDS)
        ids = [i]
        for _ in range(k - 1):
            ids.append(ids[-1] + rnd.choice([1, 1, 2, 3]))
        if all(j in O.words and O.words[j]["doc"] == O.words[i]["doc"] for j in ids):
            break
    out = []
    for n_, j in enumerate(ids):
        w = O.words[j]
        rs = O.links.get(j, [])
        t = {}
        c = rnd.random()
        if rs and c < 0.4:
            t["lemma"] = O.readings[rnd.choice(rs)]["lemma"]
        elif rs and c < 0.6:
            fs = sorted(f for f in O.feats[rnd.choice(rs)] if f.startswith(("pos:", "case:", "tense:")))
            if fs:
                t["feats"] = [rnd.choice(fs)]
        if not t:
            if w["form"].strip():
                t["form"] = w["form"]
            else:
                t["script"] = ["any", "syll"]
        if n_:
            d = j - ids[n_ - 1]
            t["min"], t["max"] = rnd.choice([(d, d), (1, d + 2), (1, 10)])
        out.append(t)
    if rnd.random() < 0.3:
        rnd.shuffle(out)
        for n_, t in enumerate(out):
            t.pop("min", None), t.pop("max", None)
            if n_:
                t["min"], t["max"] = 1, rnd.choice([6, 9])
        return out, True
    return out, False


def query():
    k = int(sys.argv[3]) if len(sys.argv) > 3 else rnd.choice([1, 1, 1, 1, 2, 2, 3, 4, 5])
    shuffled = False
    if k > 1 and rnd.random() < 0.7:
        terms, shuffled = neighbours(k)
    else:
        terms = [term(i == 0) for i in range(k)]
        terms = [t if set(t) - {"min", "max", "loose", "kept"} else dict(t, script=["any"]) for t in terms]
    q = {"terms": terms}
    if k > 1:
        q["unit"] = rnd.choice(["line", "clause", "para", "doc", "doc", "para"])
        q["anyorder"] = shuffled or rnd.random() < 0.25
    if rnd.random() < 0.5:
        q["restore"] = True
    if rnd.random() < 0.25:
        q["genres"] = rnd.sample(GENRES, rnd.randint(1, 4))
    if rnd.random() < 0.15:
        a = rnd.randint(1, 800)
        q["cth"] = rnd.choice([str(a), f"{a}-{a + rnd.randint(0, 200)}", f"{a}, {a + 5}-{a + 50}"])
    if rnd.random() < 0.12:
        name = O.docs[O.words[rnd.choice(IDS)]["doc"]]["name"]
        vol = name.split(".")[0]
        q["doc"] = rnd.choice([name, vol, vol.replace(" ", ""), name.rstrip("+"), name.lower(), vol + ".*", f"{name}, KBo 3"])
    if rnd.random() < 0.2:
        q["lang"] = rnd.choices(LANGS, [10, 2, 2, 1, 1, 1, 1])[0]
    if rnd.random() < 0.2:
        q["attested"] = True
    if rnd.random() < 0.08:
        q["translated"] = True
    return q


def consistency(q, rows):
    """The page of hits, the frequencies and the CSV must tell the same as the list of hits."""
    levels = rnd.choice([[1], [1, 2, 3, 4], [1, 2], [3, 4], [4], [2, 3]])
    sel = [r for r in rows if r[0] in levels]
    size = rnd.choice([1, 5, 20, 100])
    pages = max(1, -(-len(sel) // size))
    page = rnd.randint(1, pages)
    full = dict(q, levels=levels, size=size, page=page, context=rnd.choice([0, 0, 2, 10]))
    r = C.search(full)
    if r["total"] != len(sel) or r["pages"] != pages or r["page"] != page:
        return f"total {r['total']} != {len(sel)} or pages"
    if {int(k): v for k, v in r["counts"].items() if v} != {k: v for k, v in __import__("collections").Counter(x[0] for x in rows).items()}:
        return "counts"
    want = sel[(page - 1) * size: page * size]
    if [(h["level"], *h["ids"]) for h in r["hits"]] != want:
        return "page content"
    for h in r["hits"]:
        shown = {w["id"] for l in h["lines"] for w in l["words"]}
        if not set(h["ids"]) <= shown:
            return f"hit {h['ids']} not shown in its lines"
        if h["doc_id"] != O.words[h["ids"][0]]["doc"]:
            return "doc of the hit"
    rr = C.search(dict(full, order="random", seed=5, page=1, size=100))
    if len(rr["hits"]) != min(100, len(sel)) or not {(h["level"], *h["ids"]) for h in rr["hits"]} <= set(sel):
        return "random order"
    k = rnd.randrange(len(q["terms"]))
    for by in rnd.sample(["form", "translit", "genre", "doc", "lang", "lemma", "tag", "cltag"], 3):
        s = C.stats(dict(full, by=by, term=k))
        if s["total"] != len(sel):
            return f"stats total by {by}"
        n = sum(x[1] for x in s["rows"])
        if by in ("form", "translit", "genre", "doc", "lang") and n != len(sel):
            return f"stats by {by}: sum {n} != {len(sel)}"
        if by in ("form", "translit"):
            import collections
            c = collections.Counter(O.words[x[k + 1]][by] for x in sel)
            if dict(c) != {x[0]: x[1] for x in s["rows"]}:
                return f"stats by {by}: values"
        if by in ("lemma", "tag", "cltag") and sel:
            # every word found has a reading, unless the query did not ask about the analysis
            words = {x[k + 1] for x in sel}
            if O.has_reading_cond(q["terms"][k]) and n < len(words):
                return f"stats by {by}: {n} < {len(words)} words"
    if len(sel) <= 400:
        rows_ = list(C.export(full))
        if len(rows_) != len(sel) + 1:
            return f"export rows {len(rows_) - 1} != {len(sel)}"
        for x, row in zip(sel, rows_[1:]):
            w = O.words[x[1]]
            if row[0] != x[0] or row[4] != w["form"] or row[5] != w["translit"]:
                return f"export row of {x}"
            ctx = row[4 + 3 * len(q["terms"])]
            for i in x[1:]:
                if (O.words[i]["translit"] or O.words[i]["form"]) not in ctx:
                    return f"export context lacks word {i}"
    return None


bad = 0
times = []
for i in range(n):
    q = query()
    try:
        a = time.perf_counter()
        got = C.hits(q)
        dt = time.perf_counter() - a
    except QueryError as e:
        got, dt = f"QueryError {e}", 0
    except Exception as e:
        got, dt = f"CRASH {type(e).__name__} {e}", 0
    try:
        want = O.hits(q)
    except Exception as e:
        want = f"ORACLE {type(e).__name__} {e}"
    times.append((dt, len(got) if isinstance(got, list) else -1, q))
    if got != want:
        bad += 1
        info = {"seed": seed, "i": i, "q": q}
        if isinstance(got, list) and isinstance(want, list):
            g, w_ = set(got), set(want)
            info.update(got=len(got), want=len(want), extra=sorted(g - w_)[:5], missing=sorted(w_ - g)[:5],
                        order=g == w_)
        else:
            info.update(got=str(got)[:200], want=str(want)[:200] if not isinstance(want, list) else len(want))
        print("DIFF", json.dumps(info, ensure_ascii=False), flush=True)
    if isinstance(got, list) and got == want:
        problem = consistency(q, got)
        if problem:
            bad += 1
            print("INCONSISTENT", problem, json.dumps(q, ensure_ascii=False), flush=True)
    if i % 25 == 24:
        print(f"... {i + 1} queries, {bad} diffs", flush=True)
times.sort(key=lambda x: -x[0])
print(f"DONE seed {seed}: {n} queries, {bad} diffs; engine median {sorted(t[0] for t in times)[n // 2] * 1000:.0f} ms, "
      f"max {times[0][0]:.2f} s; empty results {sum(t[1] == 0 for t in times)}")
for dt, k, q in times[:5]:
    print(f"SLOW {dt:.2f}s hits={k} {json.dumps(q, ensure_ascii=False)}")
