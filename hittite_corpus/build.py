"""Download TLHdig from Zenodo and build the local SQLite database."""
import collections
import json
import difflib
import hashlib
import multiprocessing as mp
import os
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.request
import zipfile

from . import corrections, dictionary, editions
from .genres import genre_of
from .morph import POSSESSIVE_TAGS, Reading, suffix_shown, bound, features, fold, lemma_keys, loose, possessive_tags
from .parse import CLAUSE_MARK, MIDDLE, chain_table, line_label, parse, spellings

EDITION = "TLHdig Beta 0.4"
DOI = "10.5281/zenodo.24373727"
URL = "https://zenodo.org/api/records/24373727/files/TLHbasisONLINE25_1_ZENODO_Beta_04.zip/content"
MD5 = "a31a1ac9808ac77432466a910ed85969"
SIZE = 78999594
SCHEMA_VERSION = "28"
# Clause marks are used only where they are dense enough to be real clauses
MAX_WORDS_PER_CLAUSE = 20

SCHEMA = """
CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE docs(id INTEGER PRIMARY KEY, name TEXT, name_k TEXT, cth INT, genre TEXT, project TEXT,
                  file TEXT, words INT, clauses INT, wellformed INT, same INT);
CREATE TABLE lines(id INTEGER PRIMARY KEY, doc INT, label TEXT, tail TEXT);
CREATE TABLE words(id INTEGER PRIMARY KEY, doc INT, line INT, clause INT, para INT, lang TEXT,
                   form TEXT, form_k TEXT, translit TEXT, translit_k TEXT, html TEXT, pre TEXT,
                   restored INT, selected INT, nread INT, place INT, script INT, derived INT, plene INT,
                   clause2 INT, place2 INT, added INT, cu TEXT, cu_kept TEXT,
                   sign_readings TEXT, same INT, oselected INT, onread INT);
CREATE TABLE loose_forms(form TEXT PRIMARY KEY, key TEXT) WITHOUT ROWID;
CREATE TABLE readings(id INTEGER PRIMARY KEY, lemma TEXT, gloss TEXT, gloss_k TEXT, tag TEXT, cls TEXT,
                      det TEXT, clitics TEXT, cltag TEXT);
CREATE TABLE lemma_keys(key TEXT, reading INT, PRIMARY KEY(key, reading)) WITHOUT ROWID;
CREATE TABLE feats(feat TEXT, reading INT, PRIMARY KEY(feat, reading)) WITHOUT ROWID;
CREATE TABLE logograms(id INTEGER PRIMARY KEY, kind TEXT, text TEXT, text_k TEXT);
CREATE TABLE logogram_links(logogram INT, word INT, PRIMARY KEY(logogram, word)) WITHOUT ROWID;
-- The analyses of a word. kind: 0 in TLHdig and with our additions alike, 1 in TLHdig only, 2 ours only.
-- Ours is all that TLHdig does not have: our corrections (corrections.py), the candidates copied to words without
-- analysis, the tags of possessive suffixes written our way, the analyses of prepositions.
-- 'links' is what TLHdig has; with our additions switched on, search.py puts its own view in its place.
-- words.selected and nread describe TLHdig, oselected and onread the same word with our additions.
CREATE TABLE links_all(reading INT, word INT, kind INT, PRIMARY KEY(reading, word)) WITHOUT ROWID;
CREATE VIEW links AS SELECT reading, word FROM links_all WHERE kind <> 2;
-- the words whose analysis is not that of TLHdig: status ok or draft (corrections.py), copy, tag, auto
CREATE TABLE corrections(word INTEGER PRIMARY KEY, status TEXT, was TEXT, note TEXT);
CREATE TABLE marks(word INTEGER PRIMARY KEY, status TEXT, note TEXT);
"""
INDEXES = """
CREATE INDEX words_line ON words(line);
CREATE INDEX words_clause ON words(clause);
CREATE INDEX words_clause2 ON words(clause2);
CREATE INDEX words_form ON words(form_k);
CREATE INDEX words_form_exact ON words(form);
CREATE INDEX loose_key ON loose_forms(key);
CREATE INDEX links_word ON links_all(word);
CREATE INDEX lemma_keys_reading ON lemma_keys(reading);
CREATE INDEX lines_doc ON lines(doc);
CREATE INDEX words_same ON words(same) WHERE same IS NOT NULL;
"""


def md5sum(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def download(path):
    """Fetch the corpus unless a verified copy is already there."""
    if os.path.exists(path) and md5sum(path) == MD5:
        print(f"Корпус уже скачан / corpus already downloaded: {path}")
        return
    print(f"Скачиваю / downloading {EDITION} ({SIZE / 1e6:.0f} MB), doi:{DOI}")
    part = path + ".part"
    req = urllib.request.Request(URL, headers={"User-Agent": "hittite-corpus"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r, open(part, "wb") as f:
            done = 0
            for block in iter(lambda: r.read(1 << 18), b""):
                f.write(block)
                done += len(block)
                progress(done, SIZE)
    except urllib.error.URLError as e:
        sys.exit(f"\nНе удалось скачать / download failed: {e}\n"
                 f"Скачайте файл вручную / download it yourself: https://zenodo.org/records/24373727\n"
                 f"и запустите / then run: python3 hittite.py setup --zip FILE")
    print()
    if md5sum(part) != MD5:
        os.remove(part)
        sys.exit("Контрольная сумма не совпала / checksum mismatch. Попробуйте ещё раз / try again.")
    os.replace(part, path)


def progress(done, total):
    if sys.stdout.isatty() or done >= total:
        print(f"\r  {100 * done / total:5.1f}%", end="", flush=True)


# ---------------------------------------------------------------- building
_zip = _table = _chains = None
_marks, _ours = {}, {}


def _open(path, marks=None, table=None, chains=None, ours=None):
    global _zip, _marks, _table, _chains, _ours
    _zip, _marks, _table, _chains, _ours = zipfile.ZipFile(path), marks or {}, table, chains, ours or {}


def file_key(name):
    """'…/CTH 3_XML_TLH/KBo 22.2.xml' -> 'CTH 3_XML_TLH/KBo 22.2', as corrections.tsv and writing.tsv name a file."""
    return "/".join(name.rsplit("/", 2)[-2:])[:-4]


def _spellings(name):
    return spellings(parse(_zip.read(name))[0].stream)


def spelling_table(zip_path, names, jobs=None):
    """{key of parse.spellings(): candidates}: for every spelling, normal form and numeral that TLHdig analyses
    somewhere, all the candidates it gives it anywhere. TLHdig gives 7,575 spellings different lists from place to
    place, and the most frequent list often lacks the right analysis. The candidates of the most frequent list
    stand first. Words without analysis get them, see parse.transfer()."""
    seen = collections.Counter()
    with mp.Pool(jobs, _open, (zip_path,)) as pool:
        for c in pool.imap_unordered(_spellings, names, chunksize=24):
            seen.update(c)
    lists = collections.defaultdict(list)
    for (key, cands), n in seen.items():
        lists[key].append((-n, -len(cands), cands))
    table = {}
    for key, found in lists.items():
        union = {}                                   # cls and det apart: the same analysis is not taken twice
        for _, _, cands in sorted(found):
            for r in cands:
                union.setdefault((r.lemma, r.gloss, r.tag, r.clitics, r.cltag), r)
        table[key] = tuple(union.values())
    return table


def _work(name):
    doc, ok = parse(_zip.read(name), _marks.get(file_key(name), ()), _table, _chains, _ours.get(file_key(name), ()))
    # 1 well-formed, 2 damaged and repaired, 0 damaged and read leniently
    return (name, doc.name, doc.manuscripts, doc.lines, doc.words, doc.n_clb, 1 if ok else 2 if doc.repaired else 0,
            doc.marked, doc.ours, doc.lost)


def corpus_files(path):
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if n.endswith(".xml") and "__MACOSX" not in n]

    def key(n):
        m = re.search(r"CTH (\d+)", n)
        return (int(m[1]) if m else 99999,
                [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", n.rsplit("/", 1)[-1])])
    return sorted(names, key=lambda n: (key(n)[0], [str(x).zfill(6) for x in key(n)[1]]))


TAG_LANG = {"HITT": "Hit", "HURR": "Hur", "HATT": "Hat", "AKK": "Akk", "LUW": "Luw", "SUM": "Sum", "PAL": "Pal"}


def word_lang(w):
    """Language of a word: what all its analyses say (a Luwian form in a Hittite text), else the language of the passage."""
    said = [{TAG_LANG[x] for x in re.findall(r"[A-Z]+", r.tag) if x in TAG_LANG} for r in w["readings"]]
    return said[0].copy().pop() if said and len(said[0]) == 1 and all(x == said[0] for x in said) else w["lang"]


def fill_forms(db, stat):
    """One word in six has no form in the source: take the usual form of the same spelling, else a rule."""
    known, best = {}, {}
    for t, f, n in db.execute("SELECT translit, form, count(*) FROM words WHERE form<>'' GROUP BY 1, 2"):
        if n > best.get(t, 0):
            known[t], best[t] = f, n
    missing = [t for t, in db.execute("SELECT DISTINCT translit FROM words WHERE form=''")]
    forms = [(t, f, fold(f)) for t in missing for f in [known.get(t) or bound(t)]]
    db.execute("CREATE TEMP TABLE forms(translit TEXT PRIMARY KEY, form TEXT, form_k TEXT)")
    db.executemany("INSERT INTO forms VALUES(?,?,?)", forms)
    cur = db.execute("""UPDATE words SET (form, form_k) =
                        (SELECT form, form_k FROM forms WHERE forms.translit = words.translit) WHERE form=''""")
    stat["derived_forms"] = cur.rowcount


COPY_RUN, COPY_SHARE = 3, 0.1


def mark_copies(db):
    """Tie together the files that hold the same tablet: in two projects, or under two CTH numbers.

    Files of one name, with or without the "+" of a join, are laid side by side word by word. Two of them are copies if runs of at least COPY_RUN
    equal words make up COPY_SHARE of the shorter one; the readings may differ elsewhere. Line numbers are of
    no use here, the projects count the lines differently.

    words.same of a word names the same word in the best analysed copy; docs.same names that copy.
    Returns (files that are further copies, words in them that have a word in another copy).
    """
    names = collections.defaultdict(list)
    for d, name, clauses in db.execute("SELECT id, name, clauses FROM docs WHERE words > 0"):
        names[name.rstrip("+ ")].append((d, clauses))        # a fragment, KBo 26.61, is also held inside its join, KBo 26.61+
    names = {name: docs for name, docs in names.items() if len(docs) > 1}
    text, analysed, of = collections.defaultdict(list), collections.Counter(), {}
    held = {d for docs in names.values() for d, _ in docs}
    for w, d, translit, sure in db.execute("SELECT id, doc, translit, oselected AND onread > 0 FROM words ORDER BY id"):
        if d in held:                            # the table has no index yet: one pass
            text[d].append((w, translit))
            analysed[d] += sure
            of[w] = d
    up = {}                                      # word or file -> another of its set

    def top(x):
        while up.get(x, x) != x:
            up[x] = x = up.get(up[x], up[x])
        return x

    def join(x, y):
        x, y = top(x), top(y)
        if x != y:
            up[x] = y
    # the best analysed copy goes first, then the one with clauses
    rank = {d: (-analysed[d], -clauses, d) for docs in names.values() for d, clauses in docs}
    for docs in names.values():
        docs = [d for d, _ in docs]
        for i, a in enumerate(docs):
            for b in docs[i + 1:]:
                runs = difflib.SequenceMatcher(None, [t for _, t in text[a]], [t for _, t in text[b]],
                                               autojunk=False).get_matching_blocks()
                long = sum(r.size for r in runs if r.size >= COPY_RUN)
                if long < COPY_RUN or long < COPY_SHARE * min(len(text[a]), len(text[b])):
                    continue
                join(("d", a), ("d", b))
                for r in runs:
                    for k in range(r.size):
                        join(text[a][r.a + k][0], text[b][r.b + k][0])
    sets = {}
    for x in list(up):
        sets.setdefault(top(x), [top(x)]).append(x)
    words, docs = [], []
    for members in sets.values():
        if isinstance(members[0], tuple):
            best = min((m[1] for m in members), key=rank.get)
            docs += [(best, m[1]) for m in members if m[1] != best]
        else:
            best = min(members, key=lambda w: (rank[of[w]], w))
            words += [(best, w) for w in members if w != best]
    db.executemany("UPDATE docs SET same = ? WHERE id = ?", docs)
    db.executemany("UPDATE words SET same = ? WHERE id = ?", words)
    return len(docs), len(words)


def _headword(lemma):
    """The first form of an entry of the glossary: 'GAM, GAM-ta, GAM-an ADV, POSP' -> 'GAM'; 'ŠÀ POSP' -> 'ŠÀ'."""
    return re.sub(r"(?:\s+(?:ADV|POSP|PREV|CONJ|PTK)\b,?)+$", "", lemma.split(",")[0].strip())


def _was(readings):
    """The readings of TLHdig as the table of corrections keeps them."""
    return json.dumps([[r.lemma, r.gloss, r.tag, r.cltag] for r in readings[:20]], ensure_ascii=False)


def build(zip_path, db_path, jobs=None, glossary=None, translated=(), corrected=None, marks=None):
    """glossary: the entries of HFR-Glossar, see dictionary.load(); translated: the editions, see editions.read();
    corrected: our analyses, see corrections.read(); marks: our marks of logograms, see writing.read()"""
    corrected = dict(corrected or {})
    marks = dict(marks or {})
    unmarked = {m for rows in marks.values() for m in rows}
    t0 = time.time()
    names = corpus_files(zip_path)
    if not names:
        sys.exit("В архиве нет файлов XML / no XML files in the archive")
    tmp = db_path + ".tmp"
    if os.path.exists(tmp):
        os.remove(tmp)
    db = sqlite3.connect(tmp)
    db.executescript("PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF; PRAGMA cache_size=-200000;" + SCHEMA)
    logos = {}
    poss_lemma, poss_notes = collections.defaultdict(collections.Counter), []
    poss_known, poss_denied, poss_wait, poss_again = set(), set(), [], []   # spellings analysed with a possessive suffix and without; words waiting
    lost, copy_notes, poss_votes = [], [], collections.Counter()
    ids, stat = {}, dict(copied=0, copied_spelling=0, copied_numeral=0, copied_form=0, copied_enclitics=0, copied_damaged=0, possessive_tags=0, possessive_auto=0, corrections=0, words=0, prepositions=0, readings=0, selected=0, single=0, added=0, added_marked=0, clause_docs=0, malformed=[], repaired=[])
    wid = lid = cid = cid2 = pid = 0
    print(f"Строю базу / building the database: {len(names)} files")
    table = spelling_table(zip_path, names, jobs)
    with mp.Pool(jobs, _open, (zip_path, marks, table, chain_table(table), corrected)) as pool:
        for did, res in enumerate(pool.imap(_work, names, chunksize=24), 1):
            name, title, mss, lines, words, n_clb, ok, marked, ours, missed = res
            unmarked -= set(marked)
            folder, base = name.rsplit("/", 2)[-2:]
            m = re.match(r"CTH (\d+)(?:.*_XML_?(.*))?", folder)
            cth = int(m[1]) if m else 0
            title = title or base[:-4]
            own = sum(not w["prep"] for w in words)
            use_cl = n_clb > 1 and own / n_clb <= MAX_WORDS_PER_CLAUSE
            if not use_cl:
                lines = [(l, t.replace(CLAUSE_MARK, "").strip()) for l, t in lines]
                for w in words:
                    w["pre"] = w["pre"].replace(CLAUSE_MARK, "").strip()
            db.execute("INSERT INTO docs VALUES(?,?,?,?,?,?,?,?,?,?,NULL)",
                       (did, title, fold(title).lower(), cth, genre_of(cth), (m and m[2]) or "", base,
                        len(words), n_clb if use_cl else 0, int(ok)))
            db.executemany("INSERT INTO lines VALUES(?,?,?,?)",
                           [(lid + i, did, line_label(l, mss), t) for i, (l, t) in enumerate(lines, 1)])
            corrected.pop(file_key(name), None)      # laid over the words in parse(), before the clauses are restored
            lost += missed
            stat["corrections"] += len(ours)
            db.executemany("INSERT INTO corrections VALUES(?,?,?,?)", [(wid + i + 1, *x) for i, x in ours.items()])
            for w in words:                          # what TLHdig has, before anything of ours is laid over it
                w["source"] = [] if w["prep"] or w.get("copied") else list(w["readings"])
                w["source_selected"] = bool(w["source"]) and w["selected"]
            for i in ours:                           # what the editor wrote by hand stands above all the rest
                words[i].pop("copied", None)
                words[i]["readings"], words[i]["selected"] = words[i].pop("ours"), True
            wrows, links, llinks = [], [], []
            for w in words:
                wid += 1
                # an Akkadian possessive suffix: one tag for it, and the word is found by it
                spelt = next((x[1] for x in w["logograms"] if x[0] == "x?"), None)
                w["logograms"] = {x for x in w["logograms"] if x[0] != "x?"}
                if not w["prep"] and w["script"] & 3:
                    suffix, key, sure = spelt or (None, None, False)
                    was = w["readings"]
                    w["readings"], tagged = possessive_tags(was, suffix, sure)
                    if w["readings"] != was:
                        stat["possessive_tags"] += 1
                        poss_notes.append((wid, "tag", _was(was), ""))
                    if tagged and suffix_shown(w["readings"], w["selected"]):
                        w["logograms"].add(("x", tagged))
                    # the same for the corpus as TLHdig has it: only what its own tags say
                    marked = possessive_tags(w["source"])[1]
                    if marked and suffix_shown(w["source"], w["source_selected"]):
                        w["logograms"].add(("xs", marked))
                        poss_known.add(key)
                        poss_votes[key, True] += 1
                        for r in w["readings"] if key else ():
                            poss_lemma[key][r.lemma, r.gloss, r.cls, r.det] += "_PPRO." in r.tag
                    elif suffix and (not was or any(not r.tag for r in was)):
                        # no analysis: the spelling is all there is
                        poss_wait.append((wid, key, suffix, sure, "" if was else w["html"]))
                    elif suffix and not sure:
                        poss_again.append((wid, key, suffix, was, w["selected"]))
                    elif suffix:
                        poss_denied.add(key)
                        poss_votes[key, False] += w["selected"] and all(r.tag.startswith("ADV") for r in was)
                if w.get("copied"):                  # TLHdig has no analysis: the candidates of the same spelling
                    copy_notes.append((wid, "copy", "[]", w["copied"]))
                    stat["copied"] += 1
                    for how in w["copied"].split(","):
                        stat["copied_" + how] += 1
                if w["marked"] and w["script"] & 3:      # not the name after a preposition that we marked
                    db.execute("INSERT INTO marks VALUES(?,?,?)", (wid, *w["marked"]))
                rids = []
                for r in w["readings"]:
                    rid = ids.get(r)
                    if rid is None:
                        rid = ids[r] = len(ids) + 1
                    rids.append(rid)
                srids = [ids.setdefault(r, len(ids) + 1) for r in w["source"]]
                links += [(r, wid, 0 if r in srids else 2) for r in dict.fromkeys(rids)]
                links += [(r, wid, 1) for r in dict.fromkeys(srids) if r not in rids]
                llinks += [(logos.setdefault(x, len(logos) + 1), wid) for x in w["logograms"]]
                stat["prepositions"] += w["prep"]
                if not w["prep"]:                    # its analysis is ours, not from the source
                    stat["readings"] += bool(rids)
                    stat["selected"] += w["selected"]
                stat["single"] += not w["prep"] and w["selected"] and len(rids) == 1
                wrows.append((wid, did, lid + w["line"] + 1, cid + w["clause"] if use_cl else None,
                              pid + w["para"], word_lang(w), w["form"], fold(w["form"]), w["translit"],
                              fold(w["translit"]), w["html"], w["pre"], w["restored"], int(w["source_selected"]),
                              len(set(srids)), w["place"] if use_cl else 0, w["script"], int(not w["form"]), w["plene"],
                              # with the boundaries we restore; a text without marks gets too few of them
                              # to say that a word is in the middle
                              cid2 + w["clause2"] if use_cl else None,
                              w["place2"] if use_cl else w["place2"] & ~MIDDLE, w["added"],
                              w["cu"], w["cu_kept"] if w["cu_kept"] != w["cu"] else None, w["sign_readings"], None,
                              int(w["selected"]), len(rids)))
                stat["added"] += w["added"]
                stat["added_marked"] += w["added"] and use_cl
            db.executemany("INSERT INTO words VALUES(" + ",".join("?" * 28) + ")", wrows)
            db.executemany("INSERT INTO links_all VALUES(?,?,?)", links)
            db.executemany("INSERT INTO logogram_links VALUES(?,?)", llinks)
            lid += len(lines)
            if words:
                cid += max(w["clause"] for w in words) + 1
                cid2 += max(w["clause2"] for w in words) + 1
                pid += max(w["para"] for w in words) + 1
            stat["clause_docs"] += use_cl
            if ok != 1:
                stat["repaired" if ok else "malformed"].append(f"{folder}/{base}")
            progress(did, len(names))
    # A word without analysis goes by its spelling and by the same spelling analysed elsewhere: BE-LÍ-NI has
    # a suffix because it is tagged so, PA-NI has none; BU-RA-A-ŠU is juniper, EGIR-ŠU both 'behind him' and 'then'
    late, hfr = [], dictionary.Logograms(glossary or ())
    for w, key, suffix, sure, html in poss_wait:
        # a spelling that TLHdig selects as an adverb more often than it tags it with the suffix stays open:
        # EGIR-ŠU 'afterwards' beside 'behind him'
        if poss_votes[key, False] > poss_votes[key, True] or not (key in poss_known or sure and key not in poss_denied):
            continue
        late.append((logos.setdefault(("x", suffix), len(logos) + 1), w))
        if html:
            # TLHdig has no analysis: ours names the word and the suffix, and nothing more. The lemma is that of
            # the same spelling analysed elsewhere, else of the glossary, else the logogram as it is written.
            twin, entry = poss_lemma[key].most_common(1), hfr.find(html)
            lemma, gloss, cls, det = twin[0][0] if twin else (_headword(entry[0][0]), entry[0][1], "", "") if entry else \
                (re.sub(r"-[^-]+(?:-NU|-NA)?$", "", key) if suffix.endswith(("NU", "NA")) else key.rsplit("-", 1)[0],
                 "", "", "")
            r = Reading(lemma, gloss, "_" + POSSESSIVE_TAGS[suffix], cls, det, "", "")
            db.execute("INSERT INTO links_all VALUES(?,?,2)", (ids.setdefault(r, len(ids) + 1), w))
            db.execute("UPDATE words SET onread = 1 WHERE id = ?", (w,))
            poss_notes.append((w, "auto", "[]", "twin" if twin else "hfr" if entry else "spelling"))
            stat["possessive_auto"] += 1
    for w, key, suffix, was, chosen in poss_again:       # analysed, but this BE-LÍ-NI was left without the suffix
        new, tagged = possessive_tags(was, suffix, True) if key in poss_known else (was, None)
        if tagged:
            db.execute("DELETE FROM links_all WHERE word = ? AND kind = 2", (w,))     # TLHdig keeps what it has
            db.execute("UPDATE links_all SET kind = 1 WHERE word = ?", (w,))
            db.executemany("INSERT INTO links_all VALUES(?,?,2) ON CONFLICT(reading, word) DO UPDATE SET kind = 0",
                           [(ids.setdefault(r, len(ids) + 1), w) for r in dict.fromkeys(new)])
            if suffix_shown(new, chosen):
                late.append((logos.setdefault(("x", tagged), len(logos) + 1), w))
            poss_notes.append((w, "tag", _was(was), ""))
            stat["possessive_tags"] += 1
    # a word that the editor corrected keeps that note
    # that the candidates are copied says more than the way the possessive suffix is written in them
    db.executemany("INSERT OR REPLACE INTO corrections VALUES(?,?,?,?)", copy_notes)
    db.executemany("INSERT INTO corrections SELECT ?,?,?,? WHERE NOT EXISTS (SELECT 1 FROM corrections WHERE word = ?1)",
                   poss_notes)
    db.executemany("INSERT OR IGNORE INTO logogram_links VALUES(?,?)", late)
    lost += [c for rows in corrected.values() for c in rows]     # no such file
    stat["corrections_lost"] = len(lost)
    stat["marks"], stat["marks_lost"] = sum(map(len, marks.values())) - len(unmarked), len(unmarked)
    print("\n  индексы / indexes ...")
    for r, i in ids.items():
        db.execute("INSERT INTO readings VALUES(?,?,?,?,?,?,?,?,?)",
                   (i, r.lemma, r.gloss, fold(r.gloss).lower(), r.tag, r.cls, r.det, r.clitics, r.cltag))
        db.executemany("INSERT OR IGNORE INTO feats VALUES(?,?)", [(f, i) for f in features(r)])
        db.executemany("INSERT OR IGNORE INTO lemma_keys VALUES(?,?)", [(k, i) for k in lemma_keys(r.lemma)])
    db.executemany("INSERT INTO logograms VALUES(?,?,?,?)",
                   [(i, kind, text, fold(text).replace("+", "-")) for (kind, text), i in logos.items()])
    stat["copies"], stat["copy_words"] = mark_copies(db)
    fill_forms(db, stat)
    db.executemany("INSERT INTO loose_forms VALUES(?,?)",
                   [(f, loose(f)) for f, in db.execute("SELECT DISTINCT form FROM words").fetchall()])
    db.executescript(INDEXES)
    stat["hfr"] = dictionary.build(db, glossary)
    stat["translations"] = editions.build(db, translated)
    stat.update(docs=len(names), words=wid, lines=lid, distinct=len(ids))
    stat["malformed"], stat["repaired"] = "\n".join(stat["malformed"]), "\n".join(stat["repaired"])
    stat.update(schema=SCHEMA_VERSION, edition=EDITION, doi=DOI)
    db.executemany("INSERT INTO meta VALUES(?,?)", [(k, str(v)) for k, v in stat.items()])
    db.commit()
    db.execute("ANALYZE")
    db.commit()
    db.close()
    os.replace(tmp, db_path)
    print(f"Готово / done: {wid:,} words, {stat['readings']:,} with analyses, "
          f"{time.time() - t0:.0f} s, {os.path.getsize(db_path) / 1e6:.0f} MB")
    if stat["corrections"] or lost:
        print(f"Наших правок разбора / our corrections applied: {stat['corrections']}")
    for c in lost:
        print(f"  правка не подошла, корпус изменился? / a correction fits no word: {c.file}, {c.line}, {c.word}")
    if marks:
        print(f"Наших помет гетерограмм / our marks of logograms applied: {stat['marks']}")
    for m in sorted(unmarked):
        print(f"  помета не подошла, корпус изменился? / a mark fits no word: {m.file}, {m.line}, {m.word}")
    for key, text in (("repaired", "Файлов с ошибками XML, исправлены при чтении / malformed files, repaired"),
                      ("malformed", "Файлов, которые не удалось прочитать как следует / files that could not be read properly")):
        if stat[key]:
            print(f"{text}: {stat[key].count(chr(10)) + 1}" + (f" ({stat[key].replace(chr(10), ', ')})" if key == "malformed" else ""))
