"""Links from the lemmas of the corpus to dictionaries.

HFR-Glossar (Hethitologie-Portal Mainz, CC BY-SA 4.0): the lists of lemmas are downloaded during setup
and matched with the lemmas of TLHdig. Both name the same words differently: šipant= is šip(p)a(n)t-, išpant-
there, so the spelling and the German meaning are compared together.
CHD (Chicago Hittite Dictionary): links to the page of the volume where the word begins, from chd.tsv, an index
of headwords and page numbers made by tools/learn_chd.py. Nothing else is taken from the dictionary.
"""
import collections
import html
import itertools
import json
import os
import re
import time
import unicodedata
import urllib.request

from .morph import fold, loose

HFR = "https://hethport.net/HFR/"
# Hittite, Sumerograms, Akkadograms, numbers, gods, places, persons, Hurrian, Hattic, Luwian, Palaic
LISTS = ("hit", "sgr", "agr", "zhl", "DN", "GN", "PN", "hur", "hat", "luw", "pal")
CAPS = ("sgr", "agr", "zhl")
LANGS = (("HURR", "hur"), ("HATT", "hat"), ("LUW", "luw"), ("PAL", "pal"))
NAMES = (("DN", "DN"), ("GN", "GN"), ("PNm", "PN"), ("PNf", "PN"), ("PN", "PN"))
DETS = {"D": "DN", "m": "PN", "f": "PN"}
CHD = "https://isac.uchicago.edu/publications/hittite-dictionary-volume-"
CHD_PARTS = r",\s*|(?<=-)/|(?<=[- ][A-D])/|\s/\s"        # between the variants of a headword
CHD_VOLUMES = {"l": "l-n", "m": "l-n", "n": "l-n", "p": "p", "b": "p", "š": "s"}
# volume: (name, its PDF, page of the PDF minus printed page)
CHD_FILES = {v: (name, f"https://isac-assets.s3.amazonaws.com/isac-publications/chd_{v}.pdf", shift)
             for v, name, shift in (("l-n", "L–N", 28), ("p", "P", 32), ("s", "Š", 44))}
STOP = {"art", "und", "oder", "ein", "eine", "einer", "eines", "einem", "einen", "der", "die", "das", "des", "dem", "den",
        "bestimmte", "bestimmter", "bestimmtes", "unbekannt", "bedeutung", "sich", "von", "auf", "mit", "zum", "zur"}
ROW = re.compile(r"<p><span class='ivs'[^>]*>.*?</span>\s*<b>\s*<a href='(glossar_suche\.php\?[^']*)'>(.*?)</a></b>(.*?)</p>", re.S)

SCHEMA = """
CREATE TABLE hfr(id INTEGER PRIMARY KEY, list TEXT, lemma TEXT, gloss TEXT, url TEXT);
CREATE TABLE hfr_links(reading INT, entry INT, sure INT, PRIMARY KEY(reading, entry)) WITHOUT ROWID;
"""


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def read_list(page, name):
    """Rows of one list of the glossary: [list, lemma, meaning, address]"""
    out = []
    for url, lemma, rest in ROW.findall(page):
        m = re.search(r"‚(.*)‘", text(rest))
        out.append([name, text(lemma), m[1] if m else text(rest), html.unescape(url)])
    return out


def load(path):
    """The glossary from the local copy or from the portal; None if neither is available."""
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)["entries"]
        except (ValueError, KeyError):
            pass                                  # a damaged copy: download again
    print("Скачиваю глоссарий HFR / downloading the HFR glossary")
    entries = []
    try:
        for name in LISTS:
            req = urllib.request.Request(f"{HFR}glossar_liste.php?gl={name}", headers={"User-Agent": "hittite-corpus"})
            with urllib.request.urlopen(req, timeout=60) as r:
                rows = read_list(r.read().decode("utf-8"), name)
            if not rows:
                raise ValueError(f"list {name} is empty, the page may have changed")
            entries += rows
            time.sleep(0.3)
    except (OSError, ValueError) as e:
        print(f"  не удалось, поиск будет работать без глоссария / failed, the search will work without it: {e}")
        return None
    with open(path + ".part", "w", encoding="utf-8") as f:
        json.dump({"source": HFR + "glossar.php", "licence": "CC BY-SA 4.0", "downloaded": time.strftime("%Y-%m-%d"),
                   "entries": entries}, f, ensure_ascii=False, indent=0)
    os.replace(path + ".part", path)
    return entries


def exact(s):
    """Capitals with their accents, which tell signs apart: ŠA is not ŠÀ. Long vowels are not marked."""
    s = unicodedata.normalize("NFD", s)
    return unicodedata.normalize("NFC", re.sub("[\u0302\u0304]", "", s))


def variants(lemma, limit=96, norm=fold):
    """All spellings named by a citation form: 'pi(ya)-' → pi, piya; 'ḫale/inna-' → halenna, halinna."""
    out = set()
    for part in re.split(r",\s+|(?<=-)/", lemma):
        choices = []
        for m in re.finditer(r"\(([^()]*)\)|([^\W\d_])/([^\W\d_])(?![^\W\d_]*-/)|(.)", part):
            if m[1] is not None:
                choices.append(("", *m[1].split("/")))
            elif m[2]:
                choices.append((m[2], m[3]))
            else:
                choices.append((m[4],))
        for x in itertools.islice(itertools.product(*choices), limit):
            x = re.sub(r"[-=˽°\s]", "", norm("".join(x)))
            if x:
                out.add(x)
    return out


def split_lemma(lemma):
    """'šakk- (II)' → 'šakk-', 'V';  'arḫa PREV' → 'arḫa', 'PREV';  'išpant- gen. c.' → 'išpant-', 'N'"""
    kind = ""
    m = re.search(r"\s(ADV|POSP|PREV|CNJ|CONJ|gen\.|luw\.|heth\.|hurr\.|\((?=[IVMP, ]+\)))", lemma)
    if m:
        kind = {"(": "V", "ADV": "ADV", "POSP": "POSP", "PREV": "PREV"}.get(m[1], "N" if "." in m[1] else "")
        lemma = re.sub(r"\s(gen\.|luw\.|heth\.|hurr\.)\s*[cn]?\.?", "", lemma[:m.start()])
    # le NEG, kinun DEMadv, MUḪALDIM 1
    return re.sub(r"\s+(\d|[A-Z]{3,}[a-z]*(\(ABBR\))?)$", "", lemma), kind


def meaning(gloss):
    """Words to compare, without articles and the like, and the whole senses: 'wie, als' → wie, als."""
    g = fold(gloss.replace("ß", "ss")).lower()
    senses = {x.strip(" !?.") for x in re.split(r"[,;/]", re.sub(r"\([^)]*\)", "", g))} - {""}
    return senses | {w for w in re.findall(r"[^\W\d_]{3,}", g) if w not in STOP}


def agree(a, b):
    """Do two meanings have a word in common (or words with the same first six letters)?"""
    return bool(a & b) or any(len(x) > 5 and len(y) > 5 and x[:6] == y[:6] for x in a for y in b)


def lists_of(lemma, tag, det=""):
    """Where the glossary would put a word."""
    marks = set(re.split(r"[^\w]+", tag))
    for mark, name in NAMES:
        if mark in marks:
            return (name,)
    if det in DETS:                                   # some tags do not say that it is a name
        return (DETS[det],)
    for mark, name in LANGS:
        if mark in marks:
            return (name, "hit")
    if re.match(r"[\dn½]", lemma) and not re.match(r"n[^\W\d_]", lemma):
        return ("zhl",)
    return ("sgr", "agr") if is_logogram(lemma) else ("hit",)


def is_logogram(lemma):
    head = re.match(r"[^\W\d_]*", lemma)[0]
    return bool(head) and head == head.upper()


def kind_of(tag, cls):
    if re.match(r"[IV]+\.", cls) or re.match(r"[123](SG|PL)\.(PRS|PST|IMP)|PTCP|INF|VBN|SUP", tag):
        return "V"
    m = re.search(r"\b(ADV|POSP|PREV)\b", tag)
    return m[1] if m else "N" if re.match(r"(FNL\(.*?\)\.)?(NOM|ACC|GEN|D/L|ABL|INS|ALL|VOC)\b", tag) else ""


class Matcher:
    """Finds the entries of the glossary for a reading. Each rule is tried only if the one before found nothing:
    same spelling and meaning; similar spelling (double letters, e/i) and same meaning; same spelling only."""

    def __init__(self, entries):
        self.strict, self.loose, self.exact = (collections.defaultdict(dict) for _ in range(3))
        for i, (name, lemma, gloss, _) in enumerate(entries, 1):
            if name == "hit" and "=" in lemma:        # nu=kan: chains of enclitics, not words
                continue
            head, kind = split_lemma(lemma)
            e = (kind, meaning(gloss), gloss)
            caps = name in CAPS
            for k in variants(head):
                self.strict[name, k if caps else k.lower()][i] = e
                self.loose[name, loose(k)][i] = e
            for k in variants(head, norm=exact if caps else fold):
                self.exact[name, k if caps else k.lower()][i] = e

    def find(self, lemma, gloss, tag, cls, det=""):
        """[(entry, sure)]: sure if the meaning agrees too."""
        names = lists_of(lemma, tag, det)
        caps = names[0] in CAPS
        mine, kind = meaning(gloss), kind_of(tag, cls)

        def look(table, keys):
            return {i: e for n in names for k in keys for i, e in table[n, k if caps else k.lower()].items()}

        def fits(e):
            return not (kind and e[0]) or kind == e[0]

        same = look(self.exact, variants(lemma, norm=exact if caps else fold))
        if not mine:                                  # nu, ta: the corpus gives no meaning
            return [(i, 1) for i, e in sorted(same.items()) if e[2].startswith("CONN") and tag.startswith("CONN")]
        stem = {re.split(r"[-=]", lemma)[0]} if caps and re.search(r"[-=]", lemma) else set()  # DINGIR-LIM → DINGIR
        for found in (same, look(self.strict, variants(lemma)),
                      look(self.loose, [loose(k) for k in variants(lemma)]) if not caps else {},
                      look(self.exact, [exact(k) for k in stem])):
            good = [i for i, e in found.items() if agree(mine, e[1]) and fits(e)]
            good = good or [i for i, e in found.items() if agree(mine, e[1])]
            if good:
                return [(i, 1) for i in sorted(good)]
        if names[0] in ("DN", "GN", "PN"):            # the same name in the list of the same kind
            own = variants(re.sub(r"\(.*?ngottheit\)|[?()]+$", "", gloss)) | variants(lemma)
            found = same or look(self.strict, own) or look(self.loose, [loose(k) for k in own])
            return [(i, 1) for i in sorted(found)]
        if names == ("zhl",):                         # 10 as the Storm-god is not the number
            return []
        return [(i, 0) for i, e in sorted(same.items()) if fits(e)]


class Logograms:
    """The meaning of a logogram for a word that the corpus leaves without analysis: DUMU.MUNUS{MEŠ}-ŠA → ‚Tochter‘.

    Only the logogram that begins the word is looked up, whole and with its accents, which tell signs apart
    (GUB is not GÙB). A longer one may differ in accents if the glossary has only one such entry (DUMU.NITA is
    DUMU.NÍTA there). An Akkadogram is found in its dictionary form only; -ŠA after a Sumerogram is not ŠA.
    Names of gods and persons are left alone: the glossary has UTU as a title, not the Sun-god."""
    WORD = re.compile(r'^((?:<sup>[^<]*</sup>)*)<b class="([sa])">([^<]*)</b>(.*)$')

    def __init__(self, entries):
        """entries: (list, lemma, meaning, address) of the glossary"""
        self.exact, self.near = collections.defaultdict(list), collections.defaultdict(list)
        for name, lemma, gloss, url in entries:
            if name not in ("sgr", "agr") or "˽" in lemma:      # LÚ˽É.GAL: two words of the text
                continue
            for part in split_lemma(lemma)[0].split(", "):
                m = re.match(r"(.*?)(?:-(\(?[a-zšḫāēīū].*))?$", part)   # NINDA-a- is NINDA with the stem a-
                key = self.key(m[1], name)
                # the ending the entry names: 'pa' of EGIR-pa, 'a-' of a stem, '' of the bare logogram
                e = (lemma, gloss, HFR + url, fold(m[2] or "").lower())
                if key and e not in self.exact[name, key]:
                    self.exact[name, key].append(e)
                    self.near[name, fold(key)].append(e)

    @staticmethod
    def key(text, name):
        text = re.sub(r"[\s°]", "", text.translate(_DIGITS))
        return fold(text.replace("-", "")) if name == "agr" else exact(text)

    def find(self, html):
        """[(lemma, meaning, address)] for the HTML of a word"""
        html = re.sub(r"[\[\]⸢⸣]", "", html)
        html = re.sub(r'(<b class="([sa])">[^<]*)</b><b class="\2">', r"\1", html)   # [EGI]R is EGIR
        html = re.sub(r'(<b class="([sa])">[^<]*)</b><b class="\2">', r"\1", html)   # every other join
        m = self.WORD.match(html)
        # a name; -ŠA; a broken É.[ or an unread sign; ZAG-ŠEŠ
        if not m or re.search(r"[Dmf]", re.sub(r"<[^>]+>|[A-Z.]{2,}", "", m[1])) or \
                re.search(r"^[-.+]|[.+]$|[x?()…]", m[3]) or re.match(r'-?<b class="s">', m[4]):
            return []
        name = "sgr" if m[2] == "s" else "agr"
        key = self.key(m[3].rstrip("-"), name)
        found = self.exact.get((name, key), [])
        if not found and name == "sgr" and len(key) > 3:
            near = self.near.get((name, fold(key)), [])
            found = near if len({e[:3] for e in near}) == 1 else []
        end = re.match(r"(?:<sup>[^<]*</sup>)*((?:-?[a-zšḫ₀-₉áàéèíìúù]+)*)", m[4])[1]
        end = fold(end.replace("-", "")).lower()
        # EGIR-pa is the entry EGIR-pa; LÚ-na-tar the stem LÚ-natar-; else the entries of the bare logogram
        best = [e for e in found if end and e[3] == end] or \
               [e for e in found if end and len(e[3]) > 2 and e[3].endswith("-") and "(" not in e[3] and end.startswith(e[3][:-1])] or \
               [e for e in found if not e[3]] or found
        out = {}
        for e in best:
            out.setdefault(e[1], e[:3])                      # one line for each meaning
        return list(out.values())


_DIGITS = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")


def read_chd():
    """The index of the CHD: spelling → [(volume, page, headword, part of speech)], strict and loose."""
    strict, near = collections.defaultdict(list), collections.defaultdict(list)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "chd.tsv"), encoding="utf-8") as f:
        for line in f:
            if line.startswith("#"):
                continue
            vol, page, head, pos, main = line.rstrip("\n").split("\t")
            row = (vol, int(page), main or head, pos)
            for part in re.split(CHD_PARTS, head):
                part = re.sub(r"^(\([^a-zšḫ]+\))?[^a-zšḫ(-]*|\s[A-D]$|\(\?\)|\([^a-z]+\)$", "", part)   # determinatives, pai- A
                if part.startswith("-"):                          # enclitics
                    continue
                for v in variants(part):
                    if v[0].lower() not in "lmnpbs":          # the second half of mai-/i(ya)-
                        continue
                    for table, key in ((strict, v.lower()), (near, loose(v))):
                        if row not in table[key]:
                            table[key].append(row)
    return strict, near


def spellings(lemma, tag, cls):
    """How dictionaries may write a lemma of the corpus, the verbs it may be derived from, the part of speech."""
    keys, kind = variants(lemma), kind_of(tag, cls)
    if lemma.endswith("=ā(e)-"):                              # paršn=ā(e)- is paršnai- there
        keys = {fold(lemma[:-6].replace("=", "")) + "ai"} | keys
    base = re.match(r"(.+)=(?:[ie]šk|k|šk)-$", lemma)         # mem=išk-, the imperfective of mema-
    derived = {fold(base[1].replace("=", "")) + x for x in ("", "a", "ai", "iya")} if base and kind == "V" else set()
    return keys, derived, kind


_chd = None


def chd(lemma, tag, det="", cls=""):
    """Where a Hittite word is in the CHD: [(volume, headword, page, address)].
    If it is not in the index, the volume only, with an empty headword and page 0."""
    global _chd
    if is_logogram(lemma) or lists_of(lemma, tag, det) != ("hit",):
        return []
    _chd = _chd or read_chd()
    keys, derived, kind = spellings(lemma, tag, cls)
    for table, norm, ks in ((_chd[0], str.lower, keys), (_chd[1], loose, keys), (_chd[0], str.lower, derived), (_chd[1], loose, derived)):
        n = collections.Counter(r for k in {norm(k) for k in ks} for r in table.get(k, ()))
        if kind in ("V", "N"):
            n = {r: c for r, c in n.items() if not r[3] or (r[3] == "v") == (kind == "V")}
        if n:
            best, out = max(n.values()), {}                   # pai-/pā- shares two forms with pai- A, pa- and one with pai- B
            for vol, page, head, _ in sorted(r for r, c in n.items() if c == best or ks is derived):
                name, url, shift = CHD_FILES[vol]
                # the headwords of the scan are the lemmas of the corpus anyway, see tools/learn_chd.py
                out[name, page] = (name, lemma.replace("=", "") if vol == "l-n" and ks is keys else head, page, f"{url}#page={page + shift}")
            return list(out.values())
    vols = {CHD_VOLUMES[p[0]] for p in (x.lstrip("(-=").lower() for x in re.split(r",\s*|(?<=-)/", lemma)) if p[:1] in CHD_VOLUMES}
    return [(CHD_FILES[v][0], "", 0, CHD + v) for v in sorted(vols)]


def read_kloekhorst():
    """The index of Kloekhorst's dictionary: spelling → [(page, words, part of speech)], strict and loose."""
    strict, near = collections.defaultdict(list), collections.defaultdict(list)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kloekhorst.tsv"), encoding="utf-8") as f:
        for line in f:
            if line.startswith("#"):
                continue
            page, head, pos = line.rstrip("\n").split("\t")
            row = (int(page), head, pos)
            for part in head.split(" / "):
                for v in variants(part):
                    for table, key in ((strict, v.lower()), (near, loose(v))):
                        if row not in table[key]:
                            table[key].append(row)
    return strict, near


_kloekhorst = None


def kloekhorst(lemma, tag, det="", cls=""):
    """Where a Hittite word is in Kloekhorst's dictionary: [(words, page)]."""
    global _kloekhorst
    if is_logogram(lemma) or lists_of(lemma, tag, det) != ("hit",):
        return []
    _kloekhorst = _kloekhorst or read_kloekhorst()
    keys, derived, kind = spellings(lemma, tag, cls)
    if re.fullmatch(r"kui[št](=|ki|ša|ta)?-?", lemma):        # kuit, kuiški, kuišša: forms of one pronoun
        keys = {"kui"}
    elif lemma == "kuwapi":                                   # treated together with it
        keys = {"kuwapiya"}
    stem = re.match(r"([^=]{3,})=(?:a|i|iya)-", lemma)       # nepiš=a- is nepiš- there
    derived = derived or ({fold(stem[1]) + x for x in ("", "ya", "ye", "iya", "yan")} if stem else set())
    for table, norm, ks in ((_kloekhorst[0], str.lower, keys), (_kloekhorst[1], loose, keys),
                            (_kloekhorst[0], str.lower, derived), (_kloekhorst[1], loose, derived)):
        n = collections.Counter(r for k in {norm(k) for k in ks} for r in table.get(k, ()))
        if kind in ("V", "N"):
            n = {r: c for r, c in n.items() if not r[2] or (r[2] == "v") == (kind == "V")}
        if n:
            best = max(n.values())
            same = {r: c for r, c in n.items() if r[1] == lemma}   # nu, not nū- or nūt-
            n, best = (same, max(same.values())) if same else (n, best)
            out = {}
            for page, head, _ in sorted((r for r, c in n.items() if c == best or ks is derived), key=lambda r: (r[0], len(r[1]))):
                out[page] = head                              # a word and its derivative on one page
            return [(head, page) for page, head in out.items()]
    return []


KLOEKHORST_PAGES = 1247                                         # pages of the thesis; one page of the PDF is one printed page


def register_pdf(path, data):
    """Remember where the user's copy of Kloekhorst's thesis is, so that the search page can open it at the right page."""
    with open(path, "rb") as f:
        body = f.read()
    counts = [int(x) for x in re.findall(rb"/Count\s+(\d+)", body)]
    shift = max(counts, default=0) - KLOEKHORST_PAGES
    if not body.startswith(b"%PDF") or not 0 <= shift <= 5:
        raise ValueError("this is not the thesis of 2007 (the book of 2008 has other page numbers)")
    with open(os.path.join(data, "kloekhorst.json"), "w", encoding="utf-8") as f:
        json.dump({"path": os.path.abspath(path), "shift": shift}, f, ensure_ascii=False)


def saved_pdf(data):
    """{path, shift} or None"""
    try:
        with open(os.path.join(data, "kloekhorst.json"), encoding="utf-8") as f:
            k = json.load(f)
        return k if os.path.exists(k["path"]) else None
    except (OSError, ValueError, KeyError):
        return None


def build(db, entries):
    """Fill the tables hfr and hfr_links."""
    db.executescript(SCHEMA)
    if not entries:
        return 0
    db.executemany("INSERT INTO hfr VALUES(?,?,?,?,?)", [(i, *e) for i, e in enumerate(entries, 1)])
    m = Matcher(entries)
    rows = []
    for rid, *r in db.execute("SELECT id, lemma, gloss, tag, cls, det FROM readings"):
        rows += [(rid, e, sure) for e, sure in m.find(*r)]
    db.executemany("INSERT INTO hfr_links VALUES(?,?,?)", rows)
    return len(entries)
