"""Read one TLHdig XML file into lines and words."""
import collections
import re
from functools import lru_cache
from html import escape
from html.parser import HTMLParser
from unicodedata import normalize
from xml.parsers import expat

from .clitics import chains, kinds
from .signs import Table
from .morph import Reading, bound, features, plene, preposition, readings
from . import corrections, writing

LANG = {"Hit": "Hit", "Hittite": "Hit", "Akk": "Akk", "Hur": "Hur", "Hat": "Hat", "Hattian": "Hat",
        "Luw": "Luw", "HLuw": "Luw", "Lu": "Luw", "Sum": "Sum", "Pal": "Pal"}
SEL_LANG = {"HURR": "Hur", "HAT": "Hat", "AKK": "Akk", "LUW": "Luw", "SUM": "Sum", "PAL": "Pal"}
BRACKET = {"del_in": "[", "del_fin": "]", "laes_in": "⸢", "laes_fin": "⸣",
           "ras_in": "*", "ras_fin": "*", "add_in": "⟨", "add_fin": "⟩"}
STYLE = {"sgr": "s", "agr": "a", "d": "d", "num": "n"}
# remarks that do not mean missing text
_NOT_LOST = re.compile(r"Rasur|erasure|unbeschr|blank|uninscribed|vacat", re.I)
CLAUSE_MARK = "<wbr>"                      # clause boundary in "pre" and in the tail of a line
FIRST, LAST, MIDDLE = 1, 2, 4              # place of a word in its clause
SUM, AKK, SYLL = 1, 2, 4                   # what a word is written with
# Determinatives and other signs written small in the transliteration: spelling in TLHdig -> one spelling
DETERMINATIVES = {x: x for x in """D m f URU KUR LÚ MUNUS GIŠ GI DUG NINDA UZU NA₄ URUDU TÚG GADA KUŠ SÍG É Ú ŠIM SAR TU₇ ḪUR.SAG
    ÍD PÚ A.ŠÀ ŠÀ IM ITU MUL GU₄ UDU PÍŠ MUŠ MUŠEN KI MEŠ ḪI.A DIDLI KAM""".split()}
DETERMINATIVES.update({"M": "m", "F": "f", "TUG": "TÚG", "NA4": "NA₄", "TU7": "TU₇", "ITI": "ITU", "SÍK": "SÍG", "I₇": "ÍD", "HUR.SAG": "ḪUR.SAG",
                       "ME.EŠ": "MEŠ", "MEŠ₄": "MEŠ", "MEŠ4": "MEŠ", "MES": "MEŠ", "HI.A": "ḪI.A", "ḪIA": "ḪI.A", "ḪÁ": "ḪI.A"})
_DET = re.compile("|".join(map(re.escape, sorted(DETERMINATIVES, key=len, reverse=True))))
_EMPTY = re.compile(r"^[\sxX….\-?!˽]*$")


# Akkadian possessive suffixes as they are written: sign(s) -> suffix. -SÚ and -ZU are -ŠU after a dental or sibilant.
POSSESSIVES = {"IA": "IA", "YA": "IA", "KA": "KA", "KI": "KI", "ŠU": "ŠU", "ŠÚ": "ŠU", "SÚ": "ŠU", "ZU": "ŠU", "ŠA": "ŠA",
               "NI": "NI", "KU-NU": "KUNU", "KI-NA": "KINA", "ŠU-NU": "ŠUNU", "ŠÚ-NU": "ŠUNU", "SÚ-NU": "ŠUNU",
               "ZU-NU": "ŠUNU", "ŠI-NA": "ŠINA"}
_POSS = re.compile(r"^(.*?)-(" + "|".join(sorted(POSSESSIVES, key=len, reverse=True)) + r")(?:-MA)?-?$")
# Akkadograms that only end like a suffix: pāšu 'axe', iškunū 'they placed', the goddess Damkina, umma šunu-ma
NOT_POSSESSIVE = {"PA-A-ŠU", "PA-ŠU", "IŠ-KU-NU", "DAM-KI-NA", "A-ŠA", "UM-MA-ŠU-NU-MA", "UM-MA-ŠU-NU"}
# after these Sumerograms -NI is the end of the Akkadian word: KASKAL-NI is ḫarrāni, EZEN₄-NI isinni, NA₄-NI abni
NI_IS_COMPLEMENT = {"KASKAL", "EZEN₄", "NA₄"}


def possessive(text, before, logogram=""):
    """The possessive suffix that an Akkadographic piece of a word ends in: (suffix, key, sure) or None.
    before: the style of the piece in front of it, logogram: its text. key names the spelling, 'A-BI-ŠU' or 'EN-NI'.
    DUMU-ŠU and A-BI-ŠU have a suffix for sure; 3-ŠU 'three times' and x-ŠU have none. Not sure: -NI and -KI at the
    end of an Akkadogram (PA-NI, IL-KI are words, BE-LÍ-NI is 'our lord') and KASKAL-NI: build.py asks how the same
    spelling is analysed elsewhere. UTU-ŠI 'My Majesty' is Šamšī 'my Sun'."""
    text = re.sub(r"[〈〉⟨⟩()?!\s]", "", normalize("NFC", text)).translate(_PLAIN_DIGITS)
    logogram = re.sub(r"[〈〉⟨⟩()?!\s]", "", normalize("NFC", logogram)).strip("-.")
    if text.strip("-") == "ŠI" and text.startswith("-") and before == "s" and logogram.split(".")[-1] == "UTU":
        return "IA", "UTU-ŠI", True
    m = _POSS.match(text)
    if not m:
        return None
    if not m[1]:                                 # the suffix alone: it must follow a logogram
        if before not in ("s", "a"):
            return None
        sure = not (m[2] == "NI" and logogram.split(".")[-1] in NI_IS_COMPLEMENT)
        return POSSESSIVES[m[2]], logogram + "-" + m[2], sure
    if text.strip("-") in NOT_POSSESSIVE or not re.search(r"[^\W\d_xX]", m[1]):
        return None
    return POSSESSIVES[m[2]], text.strip("-"), m[2] not in ("NI", "KI")


_PLAIN_DIGITS = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")


class Word:
    __slots__ = ("parts", "attrs", "clause", "para", "lang", "prep", "ours")

    def __init__(self, attrs, clause, para, lang):
        self.parts, self.attrs, self.clause, self.para, self.lang = [], attrs, clause, para, lang
        self.prep = None
        self.ours = None                         # our mark of its logograms: (status, why), see writing.py


def split_prepositions(w):
    """Make every Akkadographic preposition a word of its own.

    The source writes "ŠA LUGAL" as one word in some sections and as two in others, and always as two at the
    end of a line or before a lacuna. Splitting is the only treatment that works everywhere.
    """
    out = []
    while True:
        text, cut, marked = "", None, False
        for i, p in enumerate(w.parts):
            if p[0] == "g":
                break
            if p[0] != "t":
                continue
            m = re.search(r"[\s˽]", p[1])
            head = p[1][:m.start()] if m else p[1]
            if head and p[2] in ("d", "n"):
                break
            text += head
            marked = marked or bool(head and p[2])       # usually <aGr>, but also <sGr>A</sGr><aGr>-NA</aGr>
            if m and text:
                cut = i, m
                break
        else:
            w.prep = preposition(text) if marked else None               # the whole word
            break
        prep = preposition(text) if cut and marked else None
        if not prep:
            break
        i, m = cut
        s, st = w.parts[i][1], w.parts[i][2]
        rest = ([("t", s[m.end():], st)] if s[m.end():] else []) + w.parts[i + 1:]
        if not any(p[0] == "t" and re.search(r"\w", p[1]) for p in rest):
            w.prep = prep
            break
        first = Word({"trans": text}, w.clause, w.para, w.lang)
        first.parts, first.prep = w.parts[:i] + ([("t", s[:m.start()], st)] if s[:m.start()] else []), prep
        form = re.split(r"[\s˽]+", w.attrs.get("trans", "").strip(), maxsplit=1)
        ok = len(form) == 2 and preposition(form[0]) == prep
        second = Word({**w.attrs, "trans": form[1] if ok else ""}, w.clause, w.para, w.lang)
        second.parts = rest
        out.append(first)
        w = second
    return out + [w]


def edge(parts):
    """The bracket that stands before any text, if there is one. A determinative shows that the word is whole."""
    bracket = None
    for p in parts:
        if p[0] == "b" and p[1].startswith("del"):
            bracket = bracket or p[1]
        elif p[0] == "g":
            return None
        elif p[0] == "t" and p[1].strip():
            return None if p[2] == "d" else bracket
    return bracket


def units_of(seq):
    """A preposition and its word are two words but have one place: "A-NA LUGAL-ma" opens the clause."""
    units, joined = [], False
    for x in seq:
        if joined and x != "gap":
            units[-1].append(x)
        else:
            units.append([x])
        joined = isinstance(x, dict) and x["prep"]
    return units


def set_places(stream, key):
    """Set the place of every word in its clause.

    A word is first or last only if nothing is lost between it and the clause mark; it is in the
    middle if there are signs on both sides. Otherwise the place is unknown (0).
    """
    seq, opened = [], False
    for x in stream:
        if not isinstance(x, tuple):
            seq.append(x)
            continue
        units = units_of(seq)
        signs = [i for i, u in enumerate(units) if u != ["gap"]]
        for i, unit in enumerate(units):
            place = (FIRST * (i == 0 and opened) | LAST * (i == len(units) - 1 and x[1])
                     | MIDDLE * (bool(signs) and signs[0] < i < signs[-1]))
            for w in unit:
                if isinstance(w, dict):
                    w[key] = place
            if isinstance(unit[-1], dict) and not unit[-1]["prep"]:
                unit[-1]["logograms"] |= {("p", p["readings"][0].lemma) for p in unit[:-1]}
        seq, opened = [], x[1]


@lru_cache(None)
def _traits(r):
    """Is the reading a connective (nu, ta, šu), a word with a Wackernagel enclitic, a finite verb"""
    return (r.tag.startswith("CONN"), any("WACK" in kinds(e) for c in chains(r.tag, r.cltag) for e in c),
            "verbform:FIN" in features(r))


def _chosen(x):
    """The readings of a word that say where the clauses are: ours, if the editor wrote one for it"""
    return x.get("ours") or x["readings"]


def restore(stream):
    """Add the clause boundaries that are plainly missing in a Hittite text: before nu, ta, šu, and before a
    word with a Wackernagel enclitic that stands right after a finite verb. All the readings must agree.
    A word that has our analysis ("ours", see corrections.py) goes by it: the editor chose it.
    Also before takku 'if'. Its spelling has automatic candidates as a verb wherever the editors chose nothing,
    so one reading as the conjunction is enough; a gloss wedge right before it goes with it.

    Sets "added" and "clause2" of every word and returns the new stream.
    """
    out, added = [], 0
    last, marked, near = None, False, False      # the word before; is there a mark after it; is it adjacent
    start = None                                 # where the unit begins, if it begins with a preposition
    wedge = None                                 # a gloss wedge that is a word of its own: (its place, is there a mark before it)
    for x in stream:
        if not isinstance(x, dict):
            if isinstance(x, str) or not x[1]:
                near = False
            else:
                marked = True
            start = wedge = None
            out.append(x)
            continue
        x["added"], x["clause2"] = 0, x["clause"] + added
        if start is None:
            start = len(out)
        out.append(x)
        if x["prep"]:
            continue
        if not x["readings"] and x["translit"].strip("?!() ") in ("𒀹", "𒑱"):
            last, wedge, marked, near, start = x, (len(out) - 1, marked), False, True, None
            continue
        here, before = _chosen(x), _chosen(last) if last else []
        if x["lang"] == "Hit" and here and not marked:
            conn, wack, _ = (all(t) for t in zip(*map(_traits, here)))
            after_verb = near and last["lang"] == "Hit" and before and all(_traits(r)[2] for r in before)
            takku = any(r.lemma == "takku" and r.tag == "CNJ" for r in here)
            if takku and wedge and wedge[0] == start - 1:
                start, takku = wedge[0], not wedge[1]        # the boundary is before the wedge, if it is not there already
                conn = wack = False
            if conn or wack and after_verb or takku:
                added += 1
                for w in out[start:]:
                    w["clause2"] += 1
                out[start]["added"] = 1
                out.insert(start, ("c", True))
        last, marked, near, start, wedge = x, False, True, None, None
    return out


SIGNS = Table()


class Doc:
    def __init__(self):
        self.name = ""
        self.manuscripts = {}
        self.marked = []                         # the rows of writing.tsv that found their word
        self.lines = []      # (label, tail html)
        self.words = []      # dicts
        self.n_clb = 0
        self.repaired = False                    # the file was not well-formed and was put right, see repair()
        self.stream = []     # words, lost text ("gap"), loose signs ("sign") and clause marks ("c", is it a clb)


class Reader:
    """Event handler shared by the strict and the lenient parser. Tag names are lower-case."""

    def __init__(self, marks=()):
        self.doc = Doc()
        self.marks = collections.defaultdict(list)   # our marks of logograms, see writing.py
        for m in marks:
            self.marks[m.line, m.word].append(m)
        self.stack, self.words, self.style = [], [], []
        self.line, self.label = [], ""
        self.clause = self.para = 0
        self.linelang = self.clauselang = ""
        self.deleted = False
        self.held = []               # lines without brackets after an open "[", see flush()
        self.capture = None
        self.skip = 0
        self.seen_text = True       # is there any sign since the last "["
        self.events = []            # "gap" and "sign" in reading order
        self.seq = []                # content of the current clause

    # events -----------------------------------------------------------------
    def start(self, tag, a):
        self.stack.append(tag)
        w = self.words[-1] if self.words else None
        if self.skip or tag == "note":
            self.skip += 1
        elif tag == "w":
            lang = LANG.get(a.get("lg", "")) or self.clauselang or self.linelang
            new = Word(a, self.clause, self.para, lang)
            self.words.append(new)
            self.line.append(new)
        elif tag == "lb":
            self.flush()
            self.label = a.get("lnr", "")
            self.linelang = LANG.get(a.get("lg", ""), "")
        elif tag == "clb":
            self.clause += 1
            self.line.append(("c", True))
            self.doc.n_clb += 1
            self.clauselang = LANG.get(a.get("lg", ""), "")
        elif tag in ("parsep", "parsep_dbl"):
            self.para += 1
            self.line.append("¬" if tag == "parsep" else "═")
        elif tag == "gap":
            if a.get("t") == "line":      # text breaks off: do not join what precedes and follows
                self.clause += 1
                self.line.append(("c", False))
                self.para += 1
                self.clauselang = ""
            self.item(("g", a.get("c", "…")))
        elif tag == "space":
            self.item(("g", ""))
        elif tag in BRACKET:
            self.item(("b", tag))
        elif tag in ("corr", "subscr", "materlect"):
            if w:                                # the source sometimes leaves markup in the value: <laes_in/>MEŠ?<laes_fin/>
                w.parts.append((tag[0], re.sub(r"<[^<>]*>", "", a.get("c", ""))))
        elif tag in STYLE:
            self.style.append(STYLE[tag])
        elif tag in ("docid", "ao:txtpubl", "ao:invnr"):
            self.capture = [tag, a.get("nr", ""), ""]

    def end(self, tag):
        if self.stack:
            self.stack.pop()
        if self.skip:
            self.skip -= 1
        elif tag == "w" and self.words:
            self.words.pop()
        elif tag in STYLE and self.style:
            self.style.pop()
        elif self.capture and tag == self.capture[0]:
            _, nr, text = self.capture
            text = " ".join(text.split())
            if tag == "docid":
                self.doc.name = self.doc.name or text
            elif nr:
                self.doc.manuscripts[nr.strip("€ ")] = text
            self.capture = None

    def text(self, s):
        if self.skip:
            return
        if self.capture:
            self.capture[2] += s
        elif self.words:
            s = re.sub(r"\s+", " ", s)
            w = self.words[-1]
            if s.strip() or (s and w.parts):     # keep the space in "ŠA GEŠTIN"
                w.parts.append(("t", s, self.style[-1] if self.style and s.strip() else ""))

    def item(self, x):
        if self.words:
            self.words[-1].parts.append(x)
        elif self.label:
            self.line.append(x)

    # lines ------------------------------------------------------------------
    def flush(self, last=False):
        """Finish the current line. A line without "[" or "]" that follows an open "[" waits in self.held until
        the next bracket of the text shows whether the lacuna runs through it.

        TLHdig does not close the "[" that ends a line where the edge is lost (KBo 5.13 Vs. I 10′), so the lines
        without brackets after it are as a rule preserved text. They are inside the lacuna only if the
        restoration is seen to go on: the next bracket is "]" with text before it in its line (zi-i]k-ke-ez-zi),
        and no held line shows signs that are on the tablet (⸢ ⸣, an erasure, x, ? or !)."""
        if self.label or self.line:
            label, line, self.line = self.label, self.line, []
            parts = [p for x in line for p in (x.parts if isinstance(x, Word) else [x] if isinstance(x, tuple) else [])]
            dels = [i for i, p in enumerate(parts) if p[0] == "b" and p[1].startswith("del")]
            if not dels and not last and (self.held or self.deleted):
                self.held.append((label, line))
                return
            runs_on = bool(dels) and parts[dels[0]][1] == "del_fin" and \
                any(p[0] == "t" and re.search(r"\w", p[1]) for p in parts[:dels[0]]) and \
                not any(self.on_tablet(h) for _, h in self.held)
            self.release(runs_on)
            if not dels:                             # the last line of the text: nothing closes the bracket
                self.deleted = False
            self.emit(label, line)
        elif last:
            self.release(False)

    def release(self, restored):
        held, self.held = self.held, []
        for label, line in held:
            self.deleted = restored
            self.emit(label, line)

    @staticmethod
    def on_tablet(line):
        """Does the line show signs that the editors saw: half-broken, erased, illegible or doubtful ones."""
        for x in line:
            for p in (x.parts if isinstance(x, Word) else [x] if isinstance(x, tuple) else []):
                if p[0] == "b" and p[1][:4] in ("laes", "ras_") or isinstance(x, Word) and p[0] == "c" or \
                        p[0] == "g" and p[1] and _NOT_LOST.search(p[1]) or \
                        p[0] == "t" and re.search(r"(?<![^\s\-.])x(?![^\s\-.?!])", p[1]):
                    return True
        return False

    def emit(self, label, line):
        self.label, self.line = label, line
        # a line that begins inside a lacuna has a closing bracket first
        self.line = [y for x in self.line for y in (split_prepositions(x) if isinstance(x, Word) else [x])]
        if self.marks:
            self.line = [y for x in self.mark() for y in (self.split_marked(x) if isinstance(x, Word) and x.ours else [x])]
        dels = [p[1] for x in self.line
                for p in (x.parts if isinstance(x, Word) else [x] if isinstance(x, tuple) else [])
                if p[0] == "b" and p[1].startswith("del")]
        first = dels[0] if dels else None
        # "]..." at the start and "...[" at the end: the edge of the line is lost, even if some signs
        # are restored, and with it the place of the clause boundary
        inner = [i for i, x in enumerate(self.line) if not (isinstance(x, tuple) and x[0] == "c")]
        lost_before = inner[0] if inner and first == "del_fin" else None
        lost_after = inner[-1] if inner and dels and dels[-1] == "del_in" else None
        if first:                                    # without a bracket of its own: as flush() decided
            self.deleted = first == "del_fin"
        idx, pre = len(self.doc.lines), ""
        for i, x in enumerate(self.line):
            self.events = []
            if i == lost_before:
                self.seq.append("gap")
            if i - 1 == lost_after:
                self.seq.append("gap")
            if isinstance(x, tuple) and x[0] == "c":
                self.close_clause(x[1])
                pre += CLAUSE_MARK if x[1] else ""
            elif isinstance(x, str):
                pre += f'<i class="ps">{x}</i>'
            elif isinstance(x, tuple):
                pre += self.bracket(x[1]) if x[0] == "b" else self.gap(x[1])
                self.seq += self.events
            else:
                deleted = self.deleted
                html, plain, nodet, dead, script = self.render(x)
                if _EMPTY.match(plain):
                    pre += html + " "
                    self.seq += self.events
                    continue
                w = self.word(x, idx, html, plain, nodet, dead, pre.strip())
                w["script"] = script
                w["plene"] = self.plene
                w["cu"], w["cu_kept"], w["sign_readings"] = SIGNS.word(x.parts, deleted)
                w["logograms"] = self.logograms(x)
                w["marked"] = x.ours
                self.doc.words.append(w)
                self.seq += (["gap"] if self.events[:1] == ["gap"] else []) + [w] + \
                            (["gap"] if self.events[-1:] == ["gap"] else [])
                pre = ""
        self.events = []
        if lost_after is not None and lost_after == len(self.line) - 1:
            self.seq.append("gap")
        self.doc.lines.append((self.label.strip(), pre.strip()))
        self.line = []

    @staticmethod
    def split_marked(w):
        """A preposition that we marked is a word of its own like any other; both words keep the note."""
        out = split_prepositions(w)
        for x in out:
            x.ours = w.ours
        return out

    def mark(self):
        """The line with our marks of Sumerograms and Akkadograms laid over its words."""
        label, seen = line_label(self.label.strip(), self.doc.manuscripts), collections.Counter()
        for x in self.line:
            if isinstance(x, Word):
                key = label, writing.translit(x.parts)
                seen[key] += 1
                for m in self.marks.get(key, ()):
                    parts = writing.mark(x.parts, m.writing) if int(m.n or 1) == seen[key] else None
                    if parts:
                        x.parts, x.ours = parts, (m.status, m.note)
                        self.doc.marked.append(m)
        return self.line

    def bracket(self, tag):
        if tag == "del_in":
            self.deleted, self.seen_text = True, False
        elif tag == "del_fin":
            if self.deleted and not self.seen_text:
                self.events.append("gap")
            self.deleted, self.seen_text = False, True
        return BRACKET[tag]

    def close_clause(self, at_clb):
        self.doc.stream += self.seq + [("c", at_clb)]
        self.seq = []

    def gap(self, c):
        if not c:                                    # blank space: a loss only inside brackets
            if self.deleted:
                self.events.append("gap")
                self.seen_text = True
            return "…" if self.deleted else " "
        if not _NOT_LOST.search(c):
            self.events.append("gap")
        return "…" if c == "…" else f'<i class="gp">({escape(c.strip("()"))})</i>'

    def render(self, w):
        html = plain = nodet = ""
        dead = total = script = 0
        lost = []                                    # for every character of nodet: is it restored
        for p in w.parts:
            if p[0] == "b":
                html += self.bracket(p[1])
            elif p[0] == "g":
                html += self.gap(p[1])
            elif p[0] == "c":                        # corr: ? ! sic
                html += f"<sup>{escape(p[1])}</sup>"
            elif p[0] in "sm":                       # subscr, materlect
                html += f"<sub>{escape(p[1])}</sub>" if p[0] == "s" else f"<sup>{escape(p[1])}</sup>"
                plain += p[1]
                nodet += p[1] if p[0] == "s" else ""
            else:
                s, st = p[1], p[2]
                if st == "d":
                    html += f"<sup>{escape(s)}</sup>"
                elif st:
                    html += f'<b class="{st}">{escape(s)}</b>'
                else:
                    html += escape(s)
                    nodet += s
                if st and st != "d":
                    nodet += s
                plain += s
                for m in re.findall(r"…|[^\s….\-?!˽()]", s):
                    self.events.append("gap" if m == "…" else "sign")
                    self.seen_text = True
                if st in ("", "s", "a") and re.search(r"[^\W\d_xX]", s):
                    script |= {"s": SUM, "a": AKK, "": SYLL}[st]
                n = len(re.sub(r"[\s\-x]", "", s))
                total += n
                dead += n if self.deleted else 0
            lost += [self.deleted] * (len(nodet) - len(lost))
        dels = [p[1] for p in w.parts if p[0] == "b" and p[1].startswith("del")]
        self.plene = plene(nodet, lost, dels[:1] == ["del_fin"] and edge(w.parts) == "del_fin",
                           dels[-1:] == ["del_in"] and edge(w.parts[::-1]) == "del_in")
        return html.strip(), plain.strip(), nodet.strip(), (0 if not dead else 2 if dead == total else 1), script

    @staticmethod
    def logograms(w):
        """Sumerograms, Akkadograms and determinatives of a word:
        'ŠA LUGAL-uš' -> {('a','ŠA'), ('s','LUGAL')}; 'LÚ.MEŠ' written small -> {('d','LÚ'), ('d','MEŠ')}"""
        runs = [("", "")]
        for p in w.parts:
            if p[0] != "t":
                continue                     # brackets do not divide: Š[A
            if p[2] == runs[-1][0]:
                runs[-1] = (p[2], runs[-1][1] + p[1])
            else:
                runs.append((p[2], p[1]))
        out = set()
        before = last = ""                       # what the word is written with before this run, determinatives aside
        for st, s in runs:
            if st == "a":
                x = possessive(s, before, last)
                if x:                            # build.py takes it out again and decides
                    out.add(("x?", x))
            before, last = (before, last) if st == "d" or not re.search(r"\w", s) else (st, s)
            if st == "d":
                out |= {("d", DETERMINATIVES[x]) for x in _DET.findall(re.sub(r"[〈〉⟨⟩()?!]", "", normalize("NFC", s)))}
            if st in ("s", "a"):
                for piece in re.split(r"[\s˽]+", re.sub(r"[〈〉⟨⟩()]", "", normalize("NFC", s))):
                    piece = piece.strip("-.…")
                    if re.search(r"[^\W\d_xX]", piece):
                        out.add((st, piece))
        return out

    @staticmethod
    def word(w, line, html, plain, nodet, dead, pre):
        recs = {int(k[3:]): v for k, v in w.attrs.items() if re.match(r"mrp[1-9]\d*$", k) and v}
        sel = w.attrs.get("mrp0sel") or ""
        rd, selected = ([w.prep], True) if w.prep else readings(recs, sel)
        every = rd if w.prep or not selected else readings(recs, "")[0]      # all the candidates, for spellings()
        lang = w.lang
        for t in sel.split():
            lang = SEL_LANG.get(t, lang)
        # a piece of a word at the edge of a lacuna: '[…]-zi', 'an-[…'. What is left is whole, the word is not
        torn = any(p[0] == "g" for p in w.parts) or nodet.strip()[:1] == "-" or nodet.strip()[-1:] == "-"
        return dict(line=line, clause=w.clause, para=w.para, lang=lang, form=w.attrs.get("trans") or "",
                    translit=nodet.strip("-") or plain, html=html, pre=pre, restored=dead,
                    torn=torn or not nodet.strip("-"),       # a determinative alone: the word it stood with is lost
                    selected=selected, readings=rd, candidates=every, place=0, prep=bool(w.prep))


class _Lenient(HTMLParser):
    def __init__(self, reader):
        super().__init__(convert_charrefs=True)
        self.r = reader

    def handle_starttag(self, tag, attrs):
        self.r.start(tag, {k: v or "" for k, v in attrs})

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.r.end(tag)

    def handle_endtag(self, tag):
        self.r.end(tag)

    def handle_data(self, data):
        self.r.text(data)


_TAG = re.compile(r"<(/?)([A-Za-z_][\w:.\-]*)")
_ATTR = re.compile(r"\s+([\w:.\-]+)\s*=\s*\"")
# the quote that ends a value: the next attribute or the end of the tag follows
_VALUE = re.compile(r"\"(?=\s*/?>|\s+[\w:.\-]+\s*=\s*\")")
_END = re.compile(r"\s*(/?)>")
_SIGNS = re.compile(r"[^\W_]|…")


def repair(text):
    """Make a damaged file of the source well-formed, so that it is read like the others.

    The damage is of three kinds. Pieces of markup inside the value of an attribute: trans="<kap c-"plank".
    A tag that is never closed: <sGr>DA.BI-an</w>, or a <w> that runs to the end of its line. A closing tag
    with nothing to close: x-an-zi</w>; if signs stand before it, they are a word.
    """
    out, stack, i = [], [], 0
    mark = None                                  # after the last word or line break: (place in out, depth)

    def close(n):                                # the n innermost open tags
        for _ in range(n):
            out.append(f"</{stack.pop()}>")

    def depth_of(name):
        low = [x.lower() for x in stack]
        return len(low) - low[::-1].index(name.lower()) - 1 if name.lower() in low else None
    while i < len(text):
        j = text.find("<", i)
        if j < 0:
            j = len(text)
        out.append(text[i:j].replace(">", "&gt;"))
        if j == len(text):
            break
        special = next((e for b, e in (("<?", "?>"), ("<!--", "-->"), ("<!", ">")) if text.startswith(b, j)), None)
        if special:
            k = text.find(special, j)
            k = len(text) if k < 0 else k + len(special)
            out.append(text[j:k])
            i = k
            continue
        m = _TAG.match(text, j)
        tag = m and _read_tag(text, m)
        if not tag:                              # a stray <
            out.append("&lt;")
            i = j + 1
            continue
        name, attrs, empty, i = tag
        if m[1]:                                 # a closing tag
            d = depth_of(name)
            if d is not None:
                close(len(stack) - d)
            elif name.lower() == "w" and mark and mark[1] == len(stack) and _SIGNS.search(
                    re.sub(r"<[^>]*>", "", "".join(out[mark[0]:]))):
                out.insert(mark[0], "<w>")
                out.append("</w>")
            else:
                continue
            if name.lower() == "w":
                mark = len(out), len(stack)
            continue
        if name.lower() in ("w", "lb") and depth_of("w") is not None:
            close(len(stack) - depth_of("w"))     # words do not nest and do not cross a line break
        out.append(f"<{name}" + "".join(f' {k}="{v}"' for k, v in attrs) + ("/>" if empty else ">"))
        if not empty:
            stack.append(name)
        if name.lower() == "lb":
            mark = len(out), len(stack)
    close(len(stack))
    return "".join(out)


def _read_tag(text, m):
    """-> (name, [(attribute, repaired value)], is it empty, where it ends) or None if this is not a tag"""
    name, i, attrs = m[2], m.end(), []
    while not m[1]:
        a = _ATTR.match(text, i)
        if not a:
            break
        e = _VALUE.search(text, a.end())
        if not e:
            return None
        value, i = text[a.end():e.start()], e.end()
        if "<" in value or '"' in value:
            # a form with markup in it is lost: the form will be made from the signs; elsewhere the markup goes
            value = "" if a[1] == "trans" else re.sub(r"<[^<>]*>", "", value)
        attrs.append((a[1], value.replace("<", "&lt;").replace('"', "&quot;")))
    e = _END.match(text, i)
    return e and (name, attrs, bool(e[1]), e.end())


def line_label(label, manuscripts):
    """'{€2+1} obv. 3' -> 'KUB 5.7 + KBo 55.200, obv. 3'"""
    m = re.match(r"\{€?([\d+€ ]+)\}\s*(.*)", label)
    if not m:
        return label
    sigla = [manuscripts.get(x.strip("€ "), "") for x in m[1].split("+")]
    return ((" + ".join(filter(None, sigla)) + ", ") if any(sigla) else "") + m[2]


def _whole(x):
    """A word that is all there and all read: its spelling can be compared with the same spelling elsewhere."""
    return not x["restored"] and _legible(x)


def _legible(x):
    """A word of which every sign is read or restored by the editors: not a piece at a lacuna, no x, and no
    (-), with which the editors say that the word may go on or that two words may be one."""
    return bool(x["translit"]) and not x.get("torn") and not re.search(r"[x…]|\(-\)", x["translit"])


_FRACTIONS = {"1/2": "½", "1/3": "⅓", "2/3": "⅔", "1/4": "¼"}


def clean(translit):
    """A spelling in one way of writing: 1/2 -> ½"""
    return _FRACTIONS.get(translit, translit)


def _spelt(stream, damaged=False):
    """The whole words of a text with what their candidates depend on: (word, (spelling, language, is it after an
    Akkadian preposition)). After a preposition TLHdig gives a noun other candidates: '…:D/L.SG'.
    damaged: also the words that are damaged or restored, if the editors read or restore every sign."""
    after = False
    for x in stream:
        if isinstance(x, dict):
            if not x["prep"] and (_legible(x) if damaged else _whole(x)):
                yield x, (clean(x["translit"]), x["lang"], after)
            after = x["prep"]
        else:
            after = False


_NUMERAL = re.compile(r"\d+|[½⅓⅔¼]")


def normal(translit):
    """The key of a spelling that leaves out how the same word form is written: a-na, a+na and ana; ka₄-du
    and qa-du; Ḫa-at-ti and ḫa-at-ti; ši-pa-an-ti and ši-ip-pa-an-ti. It is the bound form of morph.bound()
    without the capital letter of a name. "" if nothing of a word is there (a gloss wedge)."""
    signs = translit.split("-")
    first, rest = signs[0], signs[1:]
    if first[:1].isupper() and all(x == x.lower() and not x[:1].isdigit() for x in rest) and (
            len(first) > 1 and first[1:] == first[1:].lower() or len(first) == 1 and len(rest) > 1):
        translit = first[0].lower() + translit[1:]           # Ḫa-at-ti, A-ri-in-na, but not LUGAL-uš or A-aš
    return bound(translit).translate(str.maketrans("bdgq", "ptkk"))


def spellings(stream):
    """Counter of (key, candidates) for the analysed words of a text: the first pass of the build. Three keys
    for a word: that of _spelt; ("form", normal form, language, after a preposition); and for a numeral
    ("numeral", spelling, after a preposition), whatever the language."""
    seen = collections.Counter()
    for x, key in _spelt(stream):
        if x["candidates"]:
            cands = tuple(x["candidates"])
            seen[key, cands] += 1
            if normal(key[0]):
                seen[("form", normal(key[0])) + key[1:], cands] += 1
            if _NUMERAL.fullmatch(key[0]):
                seen[("numeral", key[0], key[2]), cands] += 1
    return seen


_FOREIGN = {"PAL": "Pal", "LUW": "Luw", "HURR": "Hur", "HATT": "Hat"}
_FOREIGN_RE = re.compile(r"\b(%s)\b" % "|".join(_FOREIGN))


def foreign(r):
    """The languages that the tag of a reading names: 'DN.HURR.ABS' -> {'Hur'}, 'PAL.CONNn' -> {'Pal'}"""
    return {_FOREIGN[m] for m in _FOREIGN_RE.findall(r.tag)}


_CHAIN_HEAD = re.compile(r"pát(-|$)")


def chain_table(table, least=5):
    """{signs of a chain of enclitics: [(clitics, their tags)]}, learned from the words that TLHdig analyses:
    a-pé-el-pát with =pat FOC beside a-pé-el with the same lemma and tag gives 'pát'. Only chains that begin
    with -pát. tools/check_transfer.py: with them the analysis that TLHdig selects is among the candidates in
    98% of the words; with -ma in 86%, -kán 78%, -wa 73%, -ia 57%, where the signs are often a part of the stem
    or an ending. An analysis seen less than `least` times is left out."""
    seen = collections.Counter()
    for key, cands in table.items():
        if len(key) != 3 or key[0] in ("numeral", "form"):
            continue
        t, lang, after = key
        with_chain = {(r.lemma, r.tag): (r.clitics, r.cltag) for r in cands if r.clitics}
        signs = t.split("-")
        for i in range(1, len(signs) if with_chain else 0):
            base = table.get(("-".join(signs[:i]), lang, after), ())
            for c in {with_chain[r.lemma, r.tag] for r in base if not r.clitics and (r.lemma, r.tag) in with_chain}:
                seen["-".join(signs[i:]), c] += 1
    out = collections.defaultdict(list)
    for (signs, c), n in sorted(seen.items(), key=lambda x: -x[1]):
        if n >= least and _CHAIN_HEAD.match(signs):
            out[signs].append(c)
    return dict(out)


def find(t, lang, after, table, chains_=None):
    """The candidates for a spelling that TLHdig leaves without analysis, and the way they are found:
      spelling   the same spelling, language and place after a preposition;
      numeral    the same numeral in any language; a number that TLHdig analyses nowhere is a cardinal;
      form       another spelling of the same word form, see normal();
      enclitics  a word found in one of these ways, with a chain of enclitics that TLHdig analyses elsewhere."""
    def lookup(t):
        if (t, lang, after) in table:
            return table[t, lang, after], "spelling"
        if _NUMERAL.fullmatch(t):
            return table.get(("numeral", t, after)) or table.get(("numeral", t, False)) or (
                (Reading(t, t, "QUANcar", "", "", "", ""),) if t.isdigit() else ()), "numeral"
        return table.get(("form", normal(t), lang, after), ()), "form"

    found, how = lookup(t)
    signs = t.split("-")
    for i in range(len(signs) - 1, 0, -1) if not found and chains_ else ():       # the longest word first
        base, tail = lookup("-".join(signs[:i]))[0], chains_.get("-".join(signs[i:]))
        if base and tail and (i > 1 or signs[0] != signs[0].lower()):        # ni-wa: too short to tell
            return [r._replace(clitics=c, cltag=ct) for r in base if not r.clitics for c, ct in tail], "enclitics"
    return found, how


def transfer(stream, table, chains_=None):
    """Give a word that TLHdig leaves without analysis the candidates that TLHdig gives the word elsewhere.
    table: {key of spellings(): candidates}, all that TLHdig gives anywhere; chains_: see chain_table().
    The word is marked "copied" with the way the candidates were found, see find(). "damaged" is added for a
    word that is damaged or restored: the editors restore it to a whole word, it is not all on the tablet.
    Pieces of words, words with x and words with (-) get nothing.
    A candidate marked as of another language (Palaic nu) is taken only where the text has words in that
    language; if there are no other candidates, they are all taken. Nothing is selected."""
    langs = {x["lang"] for x in stream if isinstance(x, dict)}
    for x, (t, lang, after) in list(_spelt(stream, True)):
        if x["candidates"]:
            continue
        found, how = find(t, lang, after, table, chains_)
        if found:
            found = list({(r.lemma, r.gloss, r.tag, r.clitics, r.cltag): r for r in found}.values())
            x["readings"] = x["candidates"] = [r for r in found if foreign(r) <= langs] or found
            x["copied"] = how + ("" if _whole(x) else ",damaged")


def parse(data, marks=(), table=None, chains_=None, ours=()):
    """bytes -> (Doc, well_formed). A damaged file is repaired first, see doc.repaired; if that does not help,
    it is read leniently. marks: our marks of logograms for this file, see writing.py; table, chains_: see transfer()."""
    def strict(data):
        r = Reader(marks)
        p = expat.ParserCreate()
        p.buffer_text = True
        p.StartElementHandler = lambda t, a: r.start(t.lower(), a)
        p.EndElementHandler = lambda t: r.end(t.lower())
        p.CharacterDataHandler = r.text
        p.Parse(data, True)
        return r
    ok = True
    try:
        r = strict(data)
    except expat.ExpatError:
        ok = False
        text = data.decode("utf-8", "replace")
        try:
            r = strict(repair(text).encode("utf-8"))
            r.doc.repaired = True
        except expat.ExpatError:
            r = Reader(marks)
            h = _Lenient(r)
            h.feed(text)
            h.close()
    r.flush(True)
    r.close_clause(False)
    if table:
        transfer(r.doc.stream, table, chains_)
    set_places(r.doc.stream, "place")
    # our analyses are laid over the words before the boundaries are restored: šu-uš that the corpus leaves
    # without analysis opens a clause once the editor has read it as the connective
    doc = r.doc
    doc.ours, doc.lost = corrections.apply(ours, [line_label(l, doc.manuscripts) for l, _ in doc.lines], doc.words)
    set_places(restore(doc.stream), "place2")
    return r.doc, ok
