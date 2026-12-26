"""Queries over the local database.

Every hit has a level of certainty:
  1  the source selected an analysis, and all selected readings match the query
  2  the source selected several readings, only some of them match
  3  nothing is selected, but all automatic candidates match
  4  nothing is selected, and only some candidates match
"""
import collections
import json
import re
import sqlite3
import threading
import time

from . import clitics, dictionary
from .parse import SIGNS
from .morph import fold, form_query, lemma_keys, loose, spelling

# see FIRST/LAST/MIDDLE and SUM/AKK/SYLL in parse.py
PLACES = {"first": 1, "last": 2, "middle": 4}
SCRIPTS = {"any": "w.script & 3", "full": "w.script IN (1, 2, 3)", "part": "w.script & 3 AND w.script & 4",
           "sum": "w.script & 1", "akk": "w.script & 2", "syll": "w.script = 4"}
# see PLENE_ in morph.py; "any" includes the words broken at the vowel sign
PLENE = {"any": 15, "first": 1, "middle": 2, "last": 4}
UNITS = {"clause": "clause", "line": "line", "para": "para", "doc": "doc"}
GROUPS = {"form", "translit", "lemma", "tag", "cltag", "genre", "doc", "lang", "reading"}
FEATURES = ("pos", "type", "case", "number", "gender", "person", "tense", "mood", "voice", "aspect",
            "verbform", "lang", "writing")


class QueryError(ValueError):
    pass


class Limits:
    """What one query may take on a public site. On your own computer there are no limits."""
    cells = 2_400_000            # word ids in the list of hits: any query for one word fits, chains of words may not
    cache = 4_800_000            # the same for all the lists kept in memory
    seconds = 20                 # work of the database for one request
    step = 20_000                # the time is looked at after so many steps of the database
    export = 20_000              # rows of a CSV


def pattern(value, column):
    """User text with * and ? -> SQL condition. Diacritics are ignored; capitals matter if typed."""
    v = fold(value.strip())
    if not v.strip("*?"):
        raise QueryError("empty pattern")
    col = column if v != v.lower() else f"lower({column})"
    if re.search(r"[*?]", v):
        return f"{col} GLOB ?", v.replace("[", "[[]")
    return f"{col} = ?", v


def text_cond(value, column):
    """Like pattern(), but if the user typed diacritics, they must match: ŠA is not ŠÀ."""
    sql, arg = pattern(value, column + "_k")
    v = spelling(value.strip())
    if v == fold(v):
        return sql, [arg]
    case = v != v.lower()
    return (f"({sql} AND spelling({column}, {int(case)}) GLOB ?)", [arg, v.replace("[", "[[]")])


def form_cond(value, is_loose):
    """Condition for the bound form. The query may follow the source (anta) or common usage (anda)."""
    if is_loose:
        sql, arg = pattern(loose(value), "key")
        return f"w.form IN (SELECT form FROM loose_forms WHERE {sql})", [arg]
    conds = [text_cond(v, "w.form") for v in dict.fromkeys((value.strip(), form_query(value)))]
    return "(" + " OR ".join(c for c, _ in conds) + ")", [a for _, args in conds for a in args]


class _Connection(sqlite3.Connection):
    ours = False                                 # see Corpus.connect()


class Corpus:
    # Word ids in the lists of hits kept in memory on your own computer, about 500 MB: the last list is kept whatever
    # its size, the earlier ones while there is room. Six wide queries for several words in a row took 4 GB.
    KEPT = 8_000_000

    def __init__(self, path, limits=None):
        self.path = path
        self.limits = limits
        self.cache = collections.OrderedDict()
        self.akk = None
        self.same = self.tied = None             # see copies()
        self.sizes = None
        self.logograms = None                    # see render()
        self.columns = None                      # of the table words, see connect()
        self.lock = threading.Lock()

    def connect(self, limited=True, ours=True):
        """ours: with all that we add to the analyses of TLHdig (see links_all in build.py), as the page has it
        at first; without it the corpus is as TLHdig has it.

        The tables 'links' and 'words' of the database describe TLHdig. With our corrections two views of this
        connection stand in their place, so every query reads the same state of the corpus."""
        db = sqlite3.connect(f"file:{self.path}?mode=ro", uri=True, factory=_Connection)
        db.row_factory = sqlite3.Row
        db.create_function("spelling", 2, lambda s, case: spelling(s) if case else spelling(s).lower(),
                           deterministic=True)
        db.create_function("chain_fits", 3, clitics.reading_fits, deterministic=True)
        db.executescript("PRAGMA temp_store=MEMORY; PRAGMA cache_size=-100000; PRAGMA query_only=OFF;")
        if ours:
            if self.columns is None:
                self.columns = [r[1] for r in db.execute("PRAGMA main.table_info(words)")]
            swap = {"selected": "oselected AS selected", "nread": "onread AS nread"}
            db.executescript("CREATE TEMP VIEW links AS SELECT reading, word FROM links_all WHERE kind <> 1;"
                             f"CREATE TEMP VIEW words AS SELECT {', '.join(swap.get(c, c) for c in self.columns)} FROM main.words;")
            db.ours = True
        if self.limits and limited:
            end = time.monotonic() + self.limits.seconds
            db.set_progress_handler(lambda: time.monotonic() > end, self.limits.step)
        return db

    # ------------------------------------------------------------ one word
    @staticmethod
    def _reading_cond(t, one=False):
        """Conditions on the table of readings for one word of the query.

        one: the conditions are for the few readings of one word. Then each reading is looked up in the lists of
        lemmas and features. Otherwise the lists are read once for the whole corpus, which is the faster way to
        find all the words, and far too slow a way to look at twenty of them."""
        rcond, rargs = [], []

        def listed(table, cond):
            return (f"EXISTS (SELECT 1 FROM {table} x WHERE x.reading = readings.id AND {cond})" if one
                    else f"id IN (SELECT reading FROM {table} WHERE {cond})")
        if t.get("lemma", "").strip():
            # a citation form with variants, pai-/pā- or ti(ya)-, has several keys: the lemma must have them all
            keys = sorted(lemma_keys(t["lemma"])) if re.search(r"[/,()]", t["lemma"]) else []
            for key in keys or [t["lemma"].replace("=", "").strip().strip("-")]:
                c, a = pattern(key, "key")
                rcond.append(listed("lemma_keys", c))
                rargs.append(a)
        if t.get("gloss", "").strip():
            rcond.append("gloss_k LIKE ? ESCAPE '\\'")
            g = fold(t["gloss"].strip()).lower()
            rargs.append("%" + re.sub(r"([%_\\])", r"\\\1", g).replace("*", "%").replace("?", "_") + "%")
        if t.get("tag", "").strip():
            rcond.append("tag GLOB ?")
            rargs.append(t["tag"].strip().replace("[", "[[]"))
        for item in t.get("feats") or []:            # a list means "any of these"
            group = []
            for f in item if isinstance(item, list) else [item]:
                if not isinstance(f, str) or ":" not in f:
                    raise QueryError("bad feature")
                group.append(f)
            if group:
                rcond.append(listed("feats", f"feat IN ({','.join('?' * len(group))})"))
                rargs += group
        slots, mode = Corpus._clitics(t)
        if slots:
            rcond.append(listed("feats", "feat = 'clitic:ANY'") + " AND chain_fits(tag, cltag, ?)")
            rargs.append("|".join([mode] + [",".join(sorted(x)) for x in slots]))
        return rcond, rargs

    @staticmethod
    def _clitics(t):
        """The query for enclitics: {"slots": [["PPRO:ACC"], ["OBPk", "OBPs"]], "mode": "order"}"""
        q = t.get("clitics") or {}
        slots = [x for x in q.get("slots") or [] if x]
        mode = q.get("mode") or "order"
        if (mode not in clitics.MODES or len(slots) > 8
                or not all(isinstance(k, str) and re.match(r"^[\w:./]+$", k) for x in slots for k in x)):
            raise QueryError("enclitics")
        return slots, mode

    @staticmethod
    def _signs(t):
        """Sequences of cuneiform signs, any of which will do."""
        text = str(t.get("sign") or "").strip()
        if not text:
            return []
        alts = SIGNS.resolve(text)
        if not alts:
            raise QueryError(f"sign: {text}")
        return alts

    def _term(self, db, n, t, restore=False):
        """Create temp table hits<n>(id, lvl)."""
        db.execute(f"CREATE TEMP TABLE h{n}(id INTEGER PRIMARY KEY, lvl INT)")
        cond, args = [], []
        if (t.get("form") or "").strip():
            c, a = form_cond(t["form"], t.get("loose"))
            cond.append(c)
            args += a
        if (t.get("translit") or "").strip():
            c, a = text_cond(t["translit"], "w.translit")
            cond.append(c)
            args += a
        if t.get("plene"):
            if not isinstance(t["plene"], list) or not set(t["plene"]) <= set(PLENE):
                raise QueryError("plene")
            mask = 0
            for p in t["plene"]:
                mask |= PLENE[p]
            cond.append(f"w.plene & {mask}")
        if t.get("det"):
            if not isinstance(t["det"], list):
                raise QueryError("det")
            dets = [] if "ANY" in t["det"] else list(map(str, t["det"]))     # ANY: a word with any determinative
            cond.append("w.id IN (SELECT k.word FROM logograms g JOIN logogram_links k ON k.logogram = g.id WHERE g.kind = 'd'"
                        + (f" AND g.text IN ({','.join('?' * len(dets))}))" if dets else ")"))
            args += dets
        alts = self._signs(t)
        if alts:
            col = "coalesce(w.cu_kept, w.cu)" if t.get("kept") else "w.cu"
            cond.append("(" + " OR ".join([f"instr({col}, ?)"] * len(alts)) + ")")
            args += alts
        for field, kind in (("akk", "a"), ("sum", "s")):
            if (t.get(field) or "").strip() == "*":       # any Akkadogram, any Sumerogram
                cond.append(f"w.script & {2 if kind == 'a' else 1}")
            elif (t.get(field) or "").strip():
                # these are logograms anyway, so capitals in the query mean nothing
                c, a = text_cond(t[field].lower().replace("+", "-"), "g.text")
                cond.append("w.id IN (SELECT k.word FROM logograms g JOIN logogram_links k ON k.logogram = g.id "
                            f"WHERE g.kind = '{kind}' AND {c})")
                args += a
        if t.get("place"):
            if t["place"] not in PLACES:
                raise QueryError("place")
            cond.append(f"w.{'place2' if restore else 'place'} & {PLACES[t['place']]}")
        scripts = t.get("script") or []                  # one value or several: any of them
        scripts = [scripts] if isinstance(scripts, str) else scripts
        if scripts:
            if not set(scripts) <= set(SCRIPTS):
                raise QueryError("script")
            cond.append("(" + " OR ".join(f"({SCRIPTS[x]})" for x in scripts) + ")")
        for field, kind in (("prep", "p"), ("poss", "x")):   # an Akkadian preposition before the word, a possessive suffix
            chosen = t.get(field) or []
            chosen = [chosen] if isinstance(chosen, str) else [str(x) for x in chosen]
            if chosen:
                if kind == "x" and not db.ours:      # the corpus as TLHdig has it: the suffixes its own tags name
                    kind = "xs"
                sql = f"SELECT k.word FROM logograms g JOIN logogram_links k ON k.logogram = g.id WHERE g.kind = '{kind}'"
                if "ANY" in chosen:
                    cond.append(f"w.id IN ({sql})")
                else:
                    cond.append(f"w.id IN ({sql} AND g.text IN ({','.join('?' * len(chosen))}))")
                    args += chosen
        rcond, rargs = self._reading_cond(t)
        if not cond and not rcond:
            raise QueryError("empty")
        where = (" AND " + " AND ".join(cond)) if cond else ""
        if rcond:
            db.execute(f"CREATE TEMP TABLE r{n} AS SELECT id FROM readings WHERE " + " AND ".join(rcond), rargs)
            db.execute(f"""INSERT INTO h{n}
                SELECT w.id, CASE WHEN m.c = w.nread THEN 1 ELSE 2 END + CASE WHEN w.selected THEN 0 ELSE 2 END
                FROM (SELECT l.word, count(*) c FROM r{n} r CROSS JOIN links l ON l.reading = r.id
                      GROUP BY l.word) m
                JOIN words w ON w.id = m.word WHERE 1 {where}""", args)
        else:
            db.execute(f"INSERT INTO h{n} SELECT w.id, 1 FROM words w WHERE 1 {where}", args)
        return bool(rcond)

    def _docs(self, db, q):
        """Temp table of admitted documents; False for the whole corpus."""
        cond, args = [], []
        genres = [g for g in q.get("genres") or [] if isinstance(g, str)]
        if genres:
            cond.append(f"genre IN ({','.join('?' * len(genres))})")
            args += genres
        if str(q.get("cth") or "").strip():
            ors = []
            # as people type it: "CTH 291 – 292, 40," with any dash, spaces around it and a comma left at the end
            text = re.sub(r"\s*[-–—]\s*", "-", re.sub(r"cth", " ", str(q["cth"]), flags=re.I))
            for part in filter(None, re.split(r"[,;\s]+", text)):
                m = re.match(r"^(\d{1,6})(?:-(\d{1,6}))?$", part)
                if not m:
                    raise QueryError(f"CTH: {part}")
                ors.append("cth BETWEEN ? AND ?")
                args += sorted((int(m[1]), int(m[2] or m[1])))
            if ors:
                cond.append("(" + " OR ".join(ors) + ")")
        names = tablet_names(q.get("doc"))
        if not cond and not names:
            return False
        db.execute("CREATE TEMP TABLE dd(id INTEGER PRIMARY KEY)")
        db.executemany("INSERT INTO dd VALUES(?)", [(i,) for i, name in db.execute(
            "SELECT id, name_k FROM docs" + (" WHERE " + " AND ".join(cond) if cond else ""), args)
            if not names or names.search(name)])
        return True

    # ------------------------------------------------------------ whole query
    def hits(self, q):
        """-> list of (level, id1, id2, ...) in corpus order; cached."""
        key = repr(sorted((k, repr(v)) for k, v in q.items()
                          if k in ("terms", "genres", "cth", "doc", "lang", "unit", "anyorder", "attested", "translated", "restore")) + [("ours", bool(q.get("ours", True)))])
        with self.lock:
            if key in self.cache:
                self.cache.move_to_end(key)
                return self.cache[key]
        terms = q.get("terms") or []
        if not 1 <= len(terms) <= 5:
            raise QueryError("1–5 words")
        unit = UNITS.get(q.get("unit"), "line")
        if unit == "clause":
            unit = self.clause(q)
        db = self.connect(ours=bool(q.get("ours", True)))
        try:
            for i, t in enumerate(terms):
                self._term(db, i, t, bool(q.get("restore")))
            join, cond, args = ["h0 JOIN words w0 ON w0.id = h0.id"], [], []
            for i, t in enumerate(terms[1:], 1):
                try:
                    lo, hi = int(t.get("min") or 1), int(t.get("max") or 1)
                except (TypeError, ValueError):
                    raise QueryError("distance")
                if not 1 <= lo <= hi <= 200:
                    raise QueryError("distance 1–200, min ≤ max")
                p = f"w{i - 1}"
                rng = f"h{i}.id BETWEEN {p}.id+{lo} AND {p}.id+{hi}"
                if q.get("anyorder"):
                    rng = f"h{i}.id BETWEEN {p}.id-{hi} AND {p}.id+{hi} AND abs(h{i}.id-{p}.id) >= {lo}"
                join.append(f"CROSS JOIN h{i} ON {rng} CROSS JOIN words w{i} ON w{i}.id = h{i}.id "
                            f"AND w{i}.doc = {p}.doc AND w{i}.{unit} = {p}.{unit}")
            if self._docs(db, q):
                cond.append("w0.doc IN (SELECT id FROM dd)")
            if not isinstance(q.get("lang") or "", str):
                raise QueryError("lang")
            for i in range(len(terms)):
                if q.get("lang"):
                    cond.append(f"w{i}.lang = ?")
                    args.append(q["lang"])
                if q.get("attested"):
                    cond.append(f"w{i}.restored < 2")
                for j in range(i):
                    if q.get("anyorder") and i - j > 1:
                        cond.append(f"h{i}.id <> h{j}.id")
            if q.get("translated"):
                cond.append("w0.id IN (SELECT word FROM kola_words)")
            if len(terms) == 1:
                lvl = "h0.lvl"
            else:
                lvl = "max(" + ",".join(f"h{i}.lvl" for i in range(len(terms))) + ")"
            sql = (f"SELECT {lvl}, {', '.join(f'h{i}.id' for i in range(len(terms)))} FROM {' '.join(join)} "
                   + ("WHERE " + " AND ".join(cond) if cond else "") + " ORDER BY h0.id")
            top = self.limits and self.limits.cells // (len(terms) + 1)
            if top:
                sql += f" LIMIT {top + 1}"
            rows = [tuple(r) for r in db.execute(sql, args)]
            if top and len(rows) > top:              # a part of the hits would give wrong frequencies
                raise QueryError("limit:rows")
            if q.get("anyorder") and len(terms) > 1:
                # two words that both fit both places of the query are one passage, not two hits
                best = {}
                for r in rows:
                    k = tuple(sorted(r[1:]))
                    if k not in best or r[0] < best[k][0]:
                        best[k] = r
                rows = [r for r in rows if best[tuple(sorted(r[1:]))] is r]
            same = self.copies(db)
            if same:
                # a tablet that the source holds twice: the same words found in two copies are one hit,
                # of the copy where the analysis fits better, then of the better analysed copy
                best = {}
                for r in rows:
                    k = tuple(same.get(i, i) for i in r[1:])
                    if k not in best or (r[0], r[1:] != k) < (best[k][0], best[k][1:] != k):
                        best[k] = r
                if len(best) < len(rows):
                    rows = [r for r in rows if best[tuple(same.get(i, i) for i in r[1:])] is r]
        finally:
            db.close()
        with self.lock:
            self.cache[key] = rows
            most = self.limits.cache if self.limits else self.KEPT
            while len(self.cache) > 6 or (len(self.cache) > 1 and
                                          sum(len(r) * len(r[0]) for r in self.cache.values() if r) > most):
                self.cache.popitem(last=False)
        return rows

    def copies(self, db):
        """{word: the same word in the best copy of its tablet}, see mark_copies() in build.py"""
        if self.same is None:
            self.tied = {d for r in db.execute("SELECT id, same FROM docs WHERE same IS NOT NULL") for d in r}
            self.same = dict(db.execute("SELECT id, same FROM words WHERE same IS NOT NULL"))
        return self.same

    def parallels(self, db, doc, ids, restore=False):
        """The other copies of the tablet at the place of the words found: [{doc_id, doc, cth, genre, project, kind, ...}]

        kind "same": the copy reads and analyses the passage alike, it is only named. "analysis": the text is
        the same, the analysis is not. "reading": the text differs, or the copy has no such word. For the last
        two: lines, as render() gives them, and ids, the words found in that copy, None where it has none."""
        same = self.copies(db)
        if doc not in self.tied:                 # nearly always
            return []
        lines = sorted(r[0] for r in db.execute(f"SELECT DISTINCT line FROM words WHERE id IN ({','.join('?' * len(ids))})", ids))
        out = []
        for wide in (0, 2):                      # no word of these lines in a copy: look around them
            mine = db.execute("SELECT id FROM words WHERE doc = ? AND line BETWEEN ? AND ? ORDER BY id",
                              (doc, lines[0] - wide, lines[-1] + wide)).fetchall()
            heads = {same.get(w["id"], w["id"]): w["id"] for w in mine}
            hm = ",".join("?" * len(heads))
            twins = collections.defaultdict(dict)    # copy: {its word: my word}
            for r in db.execute(f"SELECT id, doc, coalesce(same, id) head FROM words WHERE doc <> ? AND "
                                f"(same IN ({hm}) OR id IN ({hm}))", [doc, *heads, *heads]):
                twins[r["doc"]][r["id"]] = heads[r["head"]]
            done = {x["doc_id"] for x in out}
            for other, pairs in twins.items():
                if other in done:
                    continue
                d = db.execute("SELECT * FROM docs WHERE id = ?", (other,)).fetchone()
                span = db.execute("SELECT min(line), max(line) FROM words WHERE id IN (%s)" % ",".join("?" * len(pairs)),
                                  list(pairs)).fetchone()
                shown = db.execute("SELECT * FROM lines WHERE id BETWEEN ? AND ? AND doc = ? ORDER BY id LIMIT 12",
                                   (span[0], span[1], other)).fetchall()
                theirs = self.render(db, shown, restore=restore)
                back = {m: w for w, m in pairs.items()}
                hit = [back.get(i) for i in ids]             # in the order of the query; None: the copy has no such word
                # whole lines are compared: what differs may stand at their edge
                a = self._text(db, mine[0]["id"], mine[-1]["id"])
                b = self._text(db, *[f(w["id"] for l in theirs for w in l["words"]) for f in (min, max)])
                kind = ("reading" if None in hit or [x[0] for x in a] != [x[0] for x in b] else
                        "analysis" if a != b else "same")
                x = dict(doc_id=d["id"], doc=d["name"], cth=d["cth"], genre=d["genre"], project=d["project"], kind=kind)
                if kind != "same":
                    x.update(lines=theirs, ids=hit, text=" ".join(t or f for t, f in db.execute(
                        "SELECT translit, form FROM words WHERE line BETWEEN ? AND ? ORDER BY id", (shown[0]["id"], shown[-1]["id"]))))
                out.append(x)
        return sorted(out, key=lambda x: x["doc_id"])

    def _text(self, db, first, last):
        """What a stretch of words looks like: [(writing, analyses)]"""
        rd = collections.defaultdict(list)
        for r in db.execute("""SELECT l.word, r.lemma, r.gloss, r.tag, r.cltag FROM links l JOIN readings r ON r.id = l.reading
                               WHERE l.word BETWEEN ? AND ? ORDER BY l.word, r.id""", (first, last)):
            rd[r[0]].append(tuple(r)[1:])
        return [(w["html"], w["selected"], rd[w["id"]]) for w in db.execute(
            "SELECT id, html, selected FROM words WHERE id BETWEEN ? AND ? ORDER BY id", (first, last))]

    @staticmethod
    def clause(q):
        """The column with the clauses: as in the source, or with the boundaries we restore."""
        return "clause2" if q.get("restore") else "clause"

    @staticmethod
    def filter(rows, q):
        levels = set(q.get("levels") or [1])
        return rows if levels >= {1, 2, 3, 4} else [r for r in rows if r[0] in levels]

    def search(self, q):
        rows = self.hits(q)
        counts = collections.Counter(r[0] for r in rows)
        sel = self.filter(rows, q)
        size = min(max(int(q.get("size") or 20), 1), 100)
        pages = max(1, -(-len(sel) // size))
        page = min(max(int(q.get("page") or 1), 1), pages)
        if q.get("order") == "random":
            import random
            sel = random.Random(int(q.get("seed") or 1)).sample(sel, len(sel))
        db = self.connect(ours=bool(q.get("ours", True)))
        try:
            part = sel[(page - 1) * size: page * size]
            return dict(total=len(sel), counts={str(k): counts[k] for k in (1, 2, 3, 4)},
                        page=page, pages=pages, signs=[self._signs(t) for t in q["terms"]], hits=[self.context(db, r, q) for r in part])
        finally:
            db.close()

    SPAN = 30                                    # lines of one passage shown without a break

    def context(self, db, row, q):
        lvl, ids = row[0], row[1:]
        col = self.clause(q)
        ws = db.execute(f"SELECT id, doc, line, {col} FROM words WHERE id IN ({','.join('?' * len(ids))})",
                        ids).fetchall()
        clauses = {w[col] for w in ws} - {None}
        ext = min(max(int(q.get("context") or 0), 0), 10)
        spans = []                               # lines to show: the clause of every word found, up to 3 lines each way
        for w in ws:
            lo = hi = w["line"]
            if w[col] is not None:
                a, b = db.execute(f"SELECT min(line), max(line) FROM words WHERE {col} = ?", (w[col],)).fetchone()
                lo, hi = max(a, lo - 3), min(b, hi + 3)
            spans.append([lo - ext, hi + ext])
        spans.sort()
        if max(b for _, b in spans) - spans[0][0] <= self.SPAN:
            spans = [[spans[0][0], max(b for _, b in spans)]]
        else:                                    # words far apart: only their surroundings, with a break between
            joined = [spans[0]]
            for a, b in spans[1:]:
                if a <= joined[-1][1] + 2:
                    joined[-1][1] = max(joined[-1][1], b)
                else:
                    joined.append([a, b])
            spans = joined
        d = db.execute("SELECT * FROM docs WHERE id=?", (ws[0]["doc"],)).fetchone()
        found, tr, shown = dict(zip(ids, q["terms"])), {}, []
        for a, b in spans:
            lines = db.execute("SELECT * FROM lines WHERE id BETWEEN ? AND ? AND doc=? ORDER BY id", (a, b, d["id"])).fetchall()
            tr.update((k["id"], k) for k in self.translations(db, lines))
            if shown:
                shown.append(dict(label="…", tail="", words=[]))
            shown += self.render(db, lines, found, q.get("restore"))
        tr = [{k: v for k, v in x.items() if k != "id"} for x in tr.values()]
        return dict(level=lvl, doc_id=d["id"], doc=d["name"], cth=d["cth"], genre=d["genre"], project=d["project"], ids=ids,
                    also=self.parallels(db, d["id"], ids, q.get("restore")),
                    tr=tr, editions=[] if tr else self.edition_links(db, d["id"]),
                    clauses=sorted(clauses), lines=shown)

    # the readings of one word that fit the query; CROSS JOIN: begin with the word, not with the lists
    FITTING = "SELECT readings.* FROM links l CROSS JOIN readings ON readings.id = l.reading WHERE l.word = ? AND "

    def render(self, db, lines, found=None, restore=False):
        if not lines:
            return []
        span = (lines[0]["id"], lines[-1]["id"])
        words = db.execute("SELECT * FROM words WHERE line BETWEEN ? AND ? ORDER BY id", span).fetchall()
        rd = collections.defaultdict(list)
        if words:
            for r in db.execute("""SELECT l.word, r.* FROM links l JOIN readings r ON r.id = l.reading
                                   WHERE l.word BETWEEN ? AND ? ORDER BY l.word, r.id""",
                                (words[0]["id"], words[-1]["id"])):
                if len(rd[r["word"]]) < 60:
                    rd[r["word"]].append([r["lemma"], r["gloss"], r["tag"], r["clitics"], r["cltag"], r["cls"]])
        for wid, t in (found or {}).items():     # show the readings that match the query first
            cond, args = self._reading_cond(t, one=True)
            if cond and len(rd[wid]) > 1:
                good = [[r["lemma"], r["gloss"], r["tag"], r["clitics"], r["cltag"], r["cls"]] for r in db.execute(
                    self.FITTING + " AND ".join(cond), [wid, *args])]
                rd[wid] = (good + [r for r in rd[wid] if r not in good])[:60]
        if self.logograms is None:               # meanings from the glossary for words without analysis
            self.logograms = dictionary.Logograms(db.execute("SELECT list, lemma, gloss, url FROM hfr").fetchall())
        ours, fixable = {}, set()
        # analyses that are not from TLHdig: ["" or draft, auto, tag, copy; what the corpus had; why].
        # They are shown only when our additions are switched on. 'fixable' are the words that differ between
        # the two states: marked as ours when the additions are on, else there is an analysis of ours to look at
        if words:
            span = (words[0]["id"], words[-1]["id"])
            fixable = {r[0] for r in db.execute("SELECT DISTINCT word FROM links_all WHERE word BETWEEN ? AND ? AND kind <> 0", span)}
            if db.ours:
                ours = {r["word"]: [{"ok": ""}.get(r["status"], r["status"]), json.loads(r["was"]), r["note"]]
                        for r in db.execute("SELECT * FROM corrections WHERE word BETWEEN ? AND ?", span)}
        marks = {}
        if words:                                # our marks of logograms, see writing.py: ["" or draft, why]
            marks = {r["word"]: [{"ok": ""}.get(r["status"], r["status"]), r["note"]] for r in db.execute(
                "SELECT * FROM marks WHERE word BETWEEN ? AND ?", (words[0]["id"], words[-1]["id"]))}
        by = collections.defaultdict(list)
        for w in words:
            by[w["line"]].append(dict(ours=ours.get(w["id"]), fix=w["id"] in fixable and not db.ours, edited=w["id"] in fixable and db.ours,
                                      mark=marks.get(w["id"]),
                                      own=[] if rd.get(w["id"]) or not w["script"] & 3 or not db.ours else self.logograms.find(w["html"]),
                                      id=w["id"], html=w["html"], pre=w["pre"], form=w["form"], derived=w["derived"], lang=w["lang"],
                                      sel=w["selected"], rest=w["restored"], read=rd.get(w["id"], []),
                                      cl=w["clause2" if restore else "clause"], added=w["added"] if restore else 0, cu=w["cu"]))
        return [dict(label=l["label"], tail=l["tail"], words=by.get(l["id"], [])) for l in lines]

    def translations(self, db, lines):
        """Kola of the critical editions on these lines: [{words, text, n, cth, lang, url, cite}], in the order of the text."""
        if not lines:
            return []
        kola = {}
        for r in db.execute("""SELECT t.word, k.id, k.n, k.text, e.cth, e.lang, e.url, e.cite FROM words w
                               JOIN kola_words t ON t.word = w.id JOIN kola k ON k.id = t.kolon JOIN editions e ON e.id = k.edition
                               WHERE w.line BETWEEN ? AND ? ORDER BY w.id, k.id""", (lines[0]["id"], lines[-1]["id"])):
            k = kola.setdefault(r["id"], dict(id=r["id"], words=[], text=r["text"], n=r["n"], cth=r["cth"], lang=r["lang"],
                                              url=f"{r['url']}#clid{r['n']}", cite=r["cite"]))
            k["words"].append(r["word"])
        return list(kola.values())

    @staticmethod
    def edition_links(db, doc):
        """Editions with a translation that we may only link to: [[cth, url, cite]]"""
        return [list(r) for r in db.execute("""SELECT e.cth, e.url, e.cite FROM edition_links l JOIN editions e ON e.id = l.edition
                                               WHERE l.doc = ? ORDER BY e.id LIMIT 12""", (doc,))]

    # ------------------------------------------------------------ statistics
    def stats(self, q):
        """Frequency list for word number q['term'] grouped by q['by']."""
        by = q.get("by")
        if by not in GROUPS:
            raise QueryError("by")
        k = int(q.get("term") or 0)
        rows = self.filter(self.hits(q), q)
        if not 0 <= k < len(q["terms"]):
            raise QueryError("term")
        db = self.connect(ours=bool(q.get("ours", True)))
        try:
            db.execute("CREATE TEMP TABLE s(id INT)")
            db.executemany("INSERT INTO s VALUES(?)", ((r[k + 1],) for r in rows))
            if by == "reading":
                return dict(total=len(rows), rows=self._sign_readings(db, q["terms"][k]), sizes={})
            if by in ("lemma", "tag", "cltag"):
                # if the query asks about the analysis, only the readings that fit it are counted
                morph, args = self._reading_cond(q["terms"][k])
                if morph:
                    db.execute("CREATE TEMP TABLE r9 AS SELECT id FROM readings WHERE " + " AND ".join(morph), args)
                    db.execute("CREATE UNIQUE INDEX temp.r9_i ON r9(id)")
                rj = "JOIN r9 ON r9.id = l.reading" if morph else ""
                val = {"lemma": "r.lemma || CASE WHEN r.gloss<>'' THEN ' «'||r.gloss||'»' ELSE '' END",
                       "tag": "r.tag", "cltag": "CASE WHEN r.cltag='' THEN '–' ELSE r.cltag END"}[by]
                # a word with several matching readings counts once for each distinct value
                sql = f"""SELECT v, count(*) n, count(DISTINCT doc) d FROM
                          (SELECT DISTINCT s.rowid, w.doc, {val} v FROM s JOIN links l ON l.word = s.id {rj}
                           JOIN readings r ON r.id = l.reading JOIN words w ON w.id = s.id)
                          GROUP BY v ORDER BY n DESC, v"""
            else:
                val = {"form": "w.form", "translit": "w.translit", "lang": "w.lang",
                       "genre": "d.genre", "doc": "d.name || ' (CTH ' || d.cth || ')'"}[by]
                sql = f"""SELECT {val} v, count(*) n, count(DISTINCT w.doc) d FROM s JOIN words w ON w.id = s.id
                          JOIN docs d ON d.id = w.doc GROUP BY v ORDER BY n DESC, v"""
            out = [list(r) for r in db.execute(sql)]
            if by == "genre" and self.sizes is None:      # a word that stands in two copies of a tablet is one word
                self.sizes = dict(db.execute("""SELECT d.genre, count(*) FROM words w JOIN docs d ON d.id = w.doc
                                                WHERE w.same IS NULL GROUP BY d.genre"""))
            sizes = self.sizes if by == "genre" else {}
            return dict(total=len(rows), rows=out, sizes=sizes)
        finally:
            db.close()

    def _sign_readings(self, db, t):
        """Occurrences of the sign by reading, for the words in the temp table s."""
        alts = self._signs(t)
        if not alts:
            raise QueryError("by")
        n, docs = collections.Counter(), collections.defaultdict(set)
        col = "coalesce(w.cu_kept, w.cu)" if t.get("kept") else "w.cu"
        for cu, r, doc, c in db.execute(f"SELECT {col}, w.sign_readings, w.doc, count(*) FROM s JOIN words w ON w.id = s.id "
                                        "GROUP BY 1, 2, 3"):
            for x in SIGNS.occurrences(cu, r, alts):
                n[x] += c
                docs[x].add(doc)
        return [[x, c, len(docs[x])] for x, c in sorted(n.items(), key=lambda y: (-y[1], y[0]))]

    LONG = 80                                    # words of one clause in the context of a CSV row

    def export(self, q):
        """Yield CSV rows for all hits."""
        rows = self.filter(self.hits(q), q)
        if self.limits and len(rows) > self.limits.export:
            raise QueryError("limit:export")
        n = len(rows[0]) - 1 if rows else 1
        head = ["level", "document", "CTH", "line"]
        for i in range(1, n + 1):
            head += [f"form{i}", f"translit{i}", f"analysis{i}"]
        yield head + ["context", "translation", "edition", "other copies", "other reading", "url"]
        db = self.connect(ours=bool(q.get("ours", True)))
        try:
            for r in rows:
                out, first, found = [], None, []
                for w in r[1:]:
                    x = db.execute("""SELECT w.*, d.name, d.cth, l.label FROM words w JOIN docs d ON d.id=w.doc
                                      JOIN lines l ON l.id=w.line WHERE w.id=?""", (w,)).fetchone()
                    first = first or x
                    found.append(x)
                    an = [" ".join(filter(None, (a["lemma"], f"‘{a['gloss']}’" if a["gloss"] else "", a["tag"],
                                                 "=" + a["cltag"] if a["cltag"] else "")))
                          for a in db.execute("""SELECT r.* FROM links l JOIN readings r ON r.id=l.reading
                                                 WHERE l.word=? LIMIT 20""", (w,))]
                    out += [x["form"], x["translit"], " | ".join(an)]
                # the clause of every word found, or its line in a text without clauses; "…" where they are apart
                text, seen, cut = {}, set(), set()
                for x in found:
                    col = self.clause(q) if x["clause"] is not None else "line"
                    if (col, x[col]) in seen:
                        continue
                    seen.add((col, x[col]))
                    part = db.execute(f"SELECT id, translit, form FROM words WHERE {col}=? ORDER BY id", (x[col],)).fetchall()
                    if len(part) > self.LONG:        # of a very long clause, what stands near the words found
                        a, b = part[0]["id"], part[-1]["id"]
                        part = [y for y in part if any(abs(y["id"] - w) <= self.LONG // 2 for w in r[1:])]
                        cut |= {part[0]["id"] - 1, part[-1]["id"] + 1} - {a - 1, b + 1}
                    text.update((y["id"], y["translit"] or y["form"]) for y in part)
                ctx, end = [], None
                for i in sorted(text):
                    if i - 1 in cut or end is not None and i != end + 1:
                        ctx.append("…")
                    ctx.append(text[i])
                    end = i
                ctx = " ".join(ctx + ["…"] * (end + 1 in cut))
                tr = db.execute("""SELECT group_concat(text, ' / '), group_concat(DISTINCT cite) FROM
                                   (SELECT DISTINCT k.id, k.text, e.cite FROM kola_words t JOIN kola k ON k.id = t.kolon
                                    JOIN editions e ON e.id = k.edition WHERE t.word = ?)""", (first["id"],)).fetchone()
                also = self.parallels(db, first["doc"], r[1:], q.get("restore"))
                yield [r[0], first["name"], first["cth"], first["label"], *out, ctx, tr[0] or "", tr[1] or "",
                       "; ".join((f"{x['doc']}: " if x["doc"] != first["name"] else "") + f"CTH {x['cth']}"
                                 + (f" ({x['project']})" if x["project"] else "") + (
                           "" if x["kind"] == "same" else ": other " + x["kind"]) for x in also),
                       " / ".join(x["text"] for x in also if x["kind"] == "reading"), tlhdig_url(first["name"])]
        finally:
            db.close()

    def document(self, doc_id, restore=False, ours=True):
        db = self.connect(ours=ours)
        try:
            d = db.execute("SELECT * FROM docs WHERE id=?", (doc_id,)).fetchone()
            if not d:
                raise QueryError("no such document")
            lines = db.execute("SELECT * FROM lines WHERE doc=? ORDER BY id", (d["id"],)).fetchall()
            return dict(doc=d["name"], cth=d["cth"], genre=d["genre"], project=d["project"],
                        lines=self.render(db, lines, restore=restore), tr=self.translations(db, lines),
                        editions=self.edition_links(db, d["id"]))
        finally:
            db.close()

    def dictionaries(self, word, ours=True):
        """Entries in dictionaries for each lemma a word may have."""
        db = self.connect(ours=ours)
        try:
            out = {}
            for r in db.execute("""SELECT r.* FROM links l JOIN readings r ON r.id=l.reading WHERE l.word=?
                                   ORDER BY r.id LIMIT 200""", (word,)).fetchall():
                x = out.setdefault((r["lemma"], r["gloss"]), dict(lemma=r["lemma"], gloss=r["gloss"], hfr={}, chd={}, kl={}))
                for e in db.execute("""SELECT h.*, k.sure FROM hfr_links k JOIN hfr h ON h.id=k.entry
                                       WHERE k.reading=? ORDER BY h.id""", (r["id"],)):
                    x["hfr"][e["url"]] = [e["lemma"], e["gloss"], dictionary.HFR + e["url"], e["sure"]]
                x["chd"].update({c[3]: c for c in dictionary.chd(r["lemma"], r["tag"], r["det"], r["cls"])})
                x["kl"].update({c[1]: c for c in dictionary.kloekhorst(r["lemma"], r["tag"], r["det"], r["cls"])})
            return [dict(x, kl=list(x["kl"].values()), hfr=list(x["hfr"].values()), chd=[c for c in x["chd"].values() if c[2] or len(x["chd"]) == 1]) for x in out.values()]
        finally:
            db.close()

    def info(self):
        # asked once when the site starts, not by a visitor: on a cold disk it may take longer than a query may
        db = self.connect(limited=False, ours=True)
        try:
            meta = dict(db.execute("SELECT key, value FROM meta"))
            feats = collections.defaultdict(list)
            for f, n in db.execute("""SELECT f.feat, count(*) FROM feats f JOIN links l ON l.reading=f.reading
                                      GROUP BY f.feat ORDER BY 2 DESC"""):
                k, v = f.split(":", 1)
                feats[k].append([v, n])
            genres = [list(r) for r in db.execute("SELECT genre, count(*), sum(words), sum(clauses>0) FROM docs GROUP BY genre")]
            langs = [list(r) for r in db.execute("SELECT lang, count(*) FROM words GROUP BY lang ORDER BY 2 DESC")]
            if self.akk is None:
                self.akk = akkadograms(db)
            return dict(meta=meta, feats=feats, genres=genres, langs=langs, akk=self.akk)
        finally:
            db.close()


STARS = 3, 20                                    # so many * in one tablet number, so many numbers with a * in the filter


def tablet_names(text):
    """The filter by tablet -> a pattern for docs.name_k, or None. Several numbers go with commas.

    A number is found whole: "KUB 1.1" is KUB 1.1 and the join KUB 1.1+, not KUB 1.13 or KUB 41.1;
    "Bo 69" is not KBo 69.1. A volume alone finds its tablets, "KBo 3"; * and ? stand for any text.
    """
    if not isinstance(text, (str, type(None))):
        raise QueryError("tablet")
    alts, stars = [], 0
    for part in re.split(r"[,;]+", fold(text or "").lower()):
        # the space between the series and the number is optional: kbo3.22
        words = re.sub(r"(?<=[^\W\d_])(?=\d)", " ", part).split()
        if not words:
            continue
        # The pattern must not make the search try the same thing in many ways: "*******x" took hours.
        # So a run of * and ? is one piece, "so many characters or more", and a space next to * means nothing.
        pieces = re.findall(r"[*?]*\*[*?]*|\?| |[^*? ]+", re.sub(r" ?\*[* ]*", "*", " ".join(words)))
        stars += any("*" in x for x in pieces)
        if sum("*" in x for x in pieces) > STARS[0] or stars > STARS[1]:
            raise QueryError("tablet: too many *")
        alts.append("".join(".{%d,}" % x.count("?") if "*" in x else "." if x == "?" else r"\s*" if x == " "
                            else re.escape(x) for x in pieces))
    return re.compile(r"(?<![^\W_])(?:" + "|".join(dict.fromkeys(alts)) + r")(?![^\W_])", re.S) if alts else None


def akkadograms(db):
    """Capitals that are Akkadograms rather than Sumerograms, hyphens left out: ANA, LIM, BELU.

    The page sets them in italics. Lemmas carry no such mark, so the list is taken from the writing of the words:
    what the corpus tags as an Akkadogram more often than as a Sumerogram, and lemmas whose words are Akkadograms.
    """
    akk, sum_ = collections.Counter(), collections.Counter()
    for kind, text, k in db.execute("""SELECT g.kind, g.text, count(*) FROM logograms g JOIN logogram_links k
                                       ON k.logogram = g.id WHERE g.kind IN ('a', 'p', 's') GROUP BY g.id"""):
        (sum_ if kind == "s" else akk)[text.strip("-").upper()] += k
    # DINGIR-LIM tagged as one Akkadogram is a slip of the source: DINGIR alone is a Sumerogram far more often
    mixed = lambda text, k: any(sum_[p] > 10 * max(k, akk[p], 1) for p in text.split("-"))
    found = {x.replace("-", "") for x, k in akk.items() if x and k > sum_[x] and not mixed(x, k)}
    for (lemma,) in db.execute("""SELECT r.lemma FROM readings r JOIN links l ON l.reading = r.id JOIN words w ON w.id = l.word
                                  WHERE r.lemma GLOB '[A-ZŠḪṢṬÁÉÍÚÀÈÌÙ]*' GROUP BY r.lemma
                                  HAVING sum(w.script & 3 = 2) > sum(w.script & 1 > 0)"""):
        if lemma == lemma.upper() and not mixed(lemma, 0):
            found.add(re.sub(r"[^\w]", "", lemma))
    return sorted(found)


def tlhdig_url(name):
    from urllib.parse import quote_plus
    return "https://hethport.net/TLHdig/tlh_xtx.php?d=" + quote_plus(name)
