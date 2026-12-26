"""Parser for the morphological records of TLHdig (attributes mrp0sel, mrp1, mrp2 ...).

A record looks like

    ḫalz=ai-@rufen@{ a → 3SG.PRS} { b → 2SG.IMP}@II.6@ += ma=aš@{ R → ...} { S → ...}@@
    lemma   @gloss@tag alternatives                @class@det += enclitics@tags

and mrp0sel names the chosen analysis: "1a" = record 1, alternative a; "1R" = record 1,
enclitic alternative R; "1all", "1sg", "1pl" = groups of alternatives.
"""
import re
import unicodedata
from collections import namedtuple

Reading = namedtuple("Reading", "lemma gloss tag cls det clitics cltag")

# circled letters/digits in front of a record are internal marks of the annotation tool
_CONTROL = re.compile(r"^[\s①-⓿°]+")
_CLITIC = re.compile(r"\s*\+\s*(?==|@)")
_ALT = re.compile(r"\{\s*([^\s→{}]+)\s*→\s*([^{}]*)\}")
_CLASSNO = re.compile(r"^[IVX\d]+(\.\d+)*\.?$")
_SEL = re.compile(r"^(\d+)(all|sg|pl|[a-z]*)([A-Z]*)$")

CASES = {"NOM", "ACC", "VOC", "GEN", "GENunh", "DAT", "LOC", "D/L", "ALL", "ABL", "INS",
         "ERG", "ESS", "OBL", "UNIV", "ABS"}
LANGS = {"HURR", "LUW", "PAL", "HATT", "SUM", "AKK"}
NAMES = {"DN", "GN", "PN", "PNm", "PNf"}
PRONOUNS = ("DEM", "PPRO", "POSS", "INT", "INDF", "IND", "REL", "PRO")
SIMPLE_POS = {"ADV": "ADV", "PREV": "PREV", "POSP": "POSP", "PREP": "PREP", "NEG": "NEG",
              "INTJ": "INTJ", "CONNn": "CONN", "CONNt": "CONN", "CONNs": "CONN", "CONNa": "CONN",
              "CNJ": "CNJ", "CNJadd": "CNJ", "CNJctr": "CNJ", "CNJdisj": "CNJ", "IRR": "PTC",
              "REF1": "PTC", "REF2": "PTC", "INDCL": "INDCL"}
CONN_LEMMA = {"CONNn": "nu", "CONNt": "ta", "CONNs": "šu"}


def _alts(field):
    """'{ a → X} { b → Y}' -> [('a','X'),('b','Y')];  'X' -> [('','X')]"""
    found = [(k, v.strip()) for k, v in _ALT.findall(field)]
    return found or [("", field.strip())]


def parse_record(raw):
    """Return (base alternatives, enclitic alternatives) or None if the record is empty."""
    raw = re.sub(r"\s+", " ", raw)
    raw = _CONTROL.sub("", raw)
    parts = _CLITIC.split(raw, maxsplit=1)
    f = [x.strip() for x in parts[0].split("@")] + [""] * 5
    lemma, gloss, tagfield, cls, det = f[:5]
    if not tagfield and cls and not _CLASSNO.match(cls):
        tagfield, cls = cls, ""
    if not lemma and not gloss and not tagfield:
        return None
    clform, clfield = "", ""
    if len(parts) > 1:
        c = parts[1].lstrip("= ").split("@") + [""] * 4
        clform, clfield = c[0].strip(), c[1].strip()
        det = det or c[3].strip() or (c[4].strip() if len(c) > 4 else "")
    det = det.strip("() ")
    base = []
    for key, tag in _alts(tagfield):
        lem, cf, ct = lemma, "", ""
        m = re.match(r"(CONN[a-z])(?:=(.*))?$", tag)
        if m:  # nu=wa=z CONNn=QUOT=REFL: the chain is written inside the base
            first, _, rest = lemma.partition("=")
            lem, cf = CONN_LEMMA.get(m[1], first), rest
            tag, ct = m[1], m[2] or ""
        base.append((key, Reading(lem, gloss, tag, cls, det, cf, ct)))
    clit = [(k, clform, t) for k, t in _alts(clfield)] if (clform or clfield) else [("", "", "")]
    return base, clit


def _join(reading, clform, cltag):
    cf = "=".join(x for x in (reading.clitics, clform.strip("=")) if x)
    ct = "=".join(x for x in (reading.cltag, cltag.strip("=")) if x)
    return reading._replace(clitics=cf, cltag=ct)


def readings(records, selector):
    """records: {number: raw string}; selector: value of mrp0sel.

    Returns (list of distinct readings, selected: bool). If the source selects something, only
    the selected readings are returned; otherwise all candidates are.
    """
    parsed = {}
    for n, raw in records.items():
        p = parse_record(raw)
        if p:
            parsed[n] = p
    chosen = []
    for tok in (selector or "").split():
        m = _SEL.match(tok)
        if not m or int(m[1]) not in parsed:
            continue
        base, clit = parsed[int(m[1])]
        low, up = m[2], m[3]
        if low in ("sg", "pl"):
            b = [r for _, r in base if low.upper() in re.split(r"[.()_]", r.tag)] or [r for _, r in base]
        elif low and low != "all":
            b = [r for k, r in base if k in low]
        else:
            b = [r for _, r in base]
        c = [x for x in clit if x[0] and x[0] in up] if up else clit
        chosen += [_join(r, x[1], x[2]) for r in b for x in (c or clit)]
    if chosen:
        return list(dict.fromkeys(chosen)), True
    out = [_join(r, x[1], x[2]) for base, clit in parsed.values() for _, r in base for x in clit]
    return list(dict.fromkeys(out)), False


def features(r):
    """Searchable features of a reading, e.g. {'pos:V', 'person:3', 'number:SG', 'tense:PRS'}."""
    out = set()
    clitics = r.cltag.split("=")
    for tag in r.tag.split("||"):
        base, *inside = tag.split("=")       # "…:D/L_bei:ADV=POSS.3SG.D/L"
        out |= _tag_features(base.strip())
        clitics += inside
    if any(c.strip() for c in clitics) or r.clitics:
        out.add("clitic:ANY")
    for c in filter(None, (x.strip(" .") for x in clitics)):
        out.add("clitic:" + c)
        head = c.split(".")[0]
        if head != c:
            out.add("clitic:" + head)
    return out


# One way to write an Akkadian possessive suffix in a tag. TLHdig has six: _DEM2/3.GEN.SG, _PPRO.3SG.GEN,
# _PPRO.3SG.M.GEN, _PPRO.3SG.D/L, =POSS.3SG…, and nothing at all.
POSSESSIVE_TAGS = {"IA": "PPRO.1SG.GEN", "KA": "PPRO.2SG.M.GEN", "KI": "PPRO.2SG.F.GEN", "ŠU": "PPRO.3SG.M.GEN",
                   "ŠA": "PPRO.3SG.F.GEN", "NI": "PPRO.1PL.GEN", "KUNU": "PPRO.2PL.M.GEN", "KINA": "PPRO.2PL.F.GEN",
                   "ŠUNU": "PPRO.3PL.M.GEN", "ŠINA": "PPRO.3PL.F.GEN"}
_SUFFIX_PART = re.compile(r"_ ?(?:(?:PPRO|POSS)\.([123])(SG|PL)(?:\.([CMF]))?|DEM2/[23])\.(?:GEN|D/L)"
                          r"((?:\.(?:SG|PL|P|F|M))*)(?:\(UNM\))?(?![A-Za-z0-9/])")
_PERSONS = {"1SG": "IA", "2SG": "KA", "3SG": "ŠU", "1PL": "NI", "2PL": "KUNU", "3PL": "ŠUNU"}
_FEMININE = {"KA": "KI", "ŠU": "ŠA", "KUNU": "KINA", "ŠUNU": "ŠINA"}
_CASE = re.compile(r"(?<![\w/])(?:NOM|ACC|GEN|D/L|DAT|LOC|ABL|INS|ALL|VOC|STF|POSP)(?![\w/])")


def _tagged_suffix(m):
    s = _PERSONS[m[1] + m[2]] if m[1] else "ŠUNU" if ".P" in m[4] else "ŠU"
    return _FEMININE.get(s, s) if m[3] == "F" or ".F" in m[4] else s


_PLAIN = str.maketrans("ĀĒĪŪÂÊÎÛ", "AEIUAEIU")
_STEM_ENDS = {"IA": ("IA", "YA"), "ŠU": ("ŠU", "SU", "ZU"), "ŠUNU": ("ŠUNU", "SUNU")}


def _ends_so(lemma, suffix):
    """BURĀŠU 'juniper' written BU-RA-A-ŠU ends in -ŠU itself. A lemma given as a spelling, A-BU-KA, says nothing."""
    return "-" not in lemma and lemma.upper().translate(_PLAIN).endswith(_STEM_ENDS.get(suffix, (suffix,)))


def suffix_shown(readings, selected):
    """Is a word with these readings found by its possessive suffix? Yes if an analysis with the suffix is selected,
    or if every candidate has it. EGIR-ŠU without a selected analysis is 'afterwards' as well as 'behind him'."""
    return bool(readings) and (selected or all(_SUFFIX_PART.search(r.tag) for r in readings))


def possessive_tags(readings, written=None, sure=False):
    """The readings of a logographic word with the possessive suffix written in one way: (readings, suffix or None).
    written: the suffix that the spelling shows, see parse.possessive(). It decides where the tag says otherwise
    (DINGIR-LIM-KU-NU tagged _DEM2/2.GEN.PL). If the spelling is sure and a nominal reading names no suffix, the
    suffix is added to its tag; =POSS.3SG…, the Hittite enclitic that TLHdig sometimes gives for it, is taken out.
    Adverbs (EGIR-ŠU 'afterwards'), verbs and words whose stem ends so (burāšu) are left alone."""
    out, found = [], None
    for r in readings:
        tag = r.tag
        if _SUFFIX_PART.search(tag):
            def one(m):
                nonlocal found
                found = written or _tagged_suffix(m)
                return "_" + POSSESSIVE_TAGS[found]
            tag = _SUFFIX_PART.sub(one, tag)
        elif written and sure and not _ends_so(r.lemma, written):
            alts = []
            for alt in tag.split("||"):
                base, *inside = alt.split("=")
                if _CASE.search(base):
                    found = written
                    base = base.rstrip() + "_" + POSSESSIVE_TAGS[written]
                    inside = [x for x in inside if not x.strip().startswith("POSS")]
                alts.append("=".join([base] + inside))
            tag = "||".join(alts)
        out.append(r if tag == r.tag else r._replace(tag=tag))
    return list(dict.fromkeys(out)), found


def _tag_features(tag):
    out = set()
    if not tag:
        return out
    if "(ABBR)" in tag:
        out.add("writing:ABBR")
    if "(UNM)" in tag:
        out.add("writing:UNM")
    tag = re.sub(r"\((?:ABBR|UNM|!|\?)\)", "", tag)
    postposition = ":POSP" in tag
    tag = tag.split("_")[0].replace("…:", "").strip(". ")
    toks = [t for t in re.split(r"[.\s]+", re.sub(r"FNL\([^)]*\)\.?", "", tag)) if t]
    pos = None
    nominal = False
    for t in toks:
        m = re.match(r"^([123])(SG|PL)$", t)
        if m:
            out |= {"person:" + m[1], "number:" + m[2]}
        elif t in LANGS:
            out.add("lang:" + t)
        elif t in NAMES:
            pos = "NAME"
            out.add("type:" + t)
        elif t in SIMPLE_POS:
            pos = pos or SIMPLE_POS[t]
            out.add("type:" + t)
        elif t.startswith("QUAN"):
            pos = "NUM"
            out.add("type:" + t)
        elif t in CASES:
            nominal = True
            out.add("case:" + t)
        elif t in ("DAT/ACC", "N/A"):
            nominal = True
            out |= {"case:DAT", "case:ACC"} if t == "DAT/ACC" else {"case:NOM", "case:ACC"}
        elif t in ("SG", "PL", "COLL"):
            out.add("number:" + t)
        elif t in ("C", "N"):
            out.add("gender:" + t)
        elif t in ("PRS", "PST"):
            pos = "V"
            out |= {"tense:" + t, "verbform:FIN"}
        elif t == "IMP":
            pos = "V"
            out |= {"mood:IMP", "verbform:FIN"}
        elif t in ("PTCP", "INF", "VBN", "SUP"):
            pos = "V"
            out.add("verbform:" + t)
        elif t == "MP":
            out.add("voice:MP")
        elif t == "IMPF":
            out.add("aspect:IMPF")
        elif t == "STF":
            nominal = True
            out.add("writing:STF")
        elif t.startswith(PRONOUNS):
            pos = "PRON"
            out.add("type:" + t)
    if postposition and pos is None:
        pos = "POSP"
    if pos is None and nominal:
        pos = "N"  # nouns and adjectives are not distinguished in the source
    if pos:
        out.add("pos:" + pos)
    return out


_SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉ₓʾʿ˽ı", "0123456789x   i")


def fold(s):
    """Remove diacritics: ḫ→h, š→s, ā→a, ₄→4. Case is kept."""
    s = unicodedata.normalize("NFD", s.translate(_SUB))
    return unicodedata.normalize("NFC", "".join(c for c in s if not unicodedata.combining(c)))


# Akkadographic prepositions: spelling -> lemma, meaning
PREPOSITIONS = {"ŠA": ("ŠA", "des/der"), "A-NA": ("ANA", "zu"), "ANA": ("ANA", "zu"), "I-NA": ("INA", "in"),
                "INA": ("INA", "in"), "IŠ-TU": ("IŠTU", "aus; mit"), "TA": ("IŠTU", "aus; mit"), "IŠTU": ("IŠTU", "aus; mit"),
                "IT-TI": ("ITTI", "mit"), "QA-DU": ("QADU", "samt"), "QÀ-DU": ("QADU", "samt"),
                "QA-DU4": ("QADU", "samt"), "AŠ-ŠUM": ("AŠŠUM", "wegen"), "PA-NI": ("PĀNI", "vor"),
                "PA-AN": ("PĀNI", "vor"), "ŠA-PAL": ("ŠAPAL", "unter")}


def preposition(text):
    """Reading of an Akkadographic preposition or None."""
    text = unicodedata.normalize("NFC", text.translate(_SUB)).replace("+", "-")
    p = PREPOSITIONS.get(re.sub(r"[〈〉⟨⟩()\s]", "", text))        # "ŠA-" is a broken word
    return p and Reading(p[0], p[1], "PREP", "", "", "", "")


def spelling(s):
    """Like fold(), but keeps the diacritics that make a difference: ŠA and ŠÀ, ša and sa. ḫ is h."""
    # composed first: a pasted ḫ may be h with a separate breve
    return unicodedata.normalize("NFC", s).translate(_SUB).replace("ḫ", "h").replace("Ḫ", "H")


def lemma_keys(lemma):
    """Search keys of a citation form: 'pai-/pā-' → pai, pa; 'iye/a-' → iye, iya; 'ḫalz=ai-' → halzai."""
    s = fold(lemma)
    out = set()
    for var in (x.strip() for x in s.split(",")):
        pieces = [p for p in var.split("/")]
        m = re.match(r"^(.*)([^\W\d_])/([^\W\d_])-?$", var)
        if m and "/" not in m[1] and not m[1].endswith("-"):
            pieces = [m[1] + m[2], m[1] + m[3]]
        for p in pieces:
            variants = [re.sub(r"\([^)]*\)", "", p), p] if "(" in p else [p]
            for v in variants:
                v = v.replace("=", "").replace("(", "").replace(")", "").strip(" -")
                if v:
                    out.add(v)
    return out


_PLAIN = str.maketrans("àáèéìíùúbdgqw", "aaeeiiuuptkku")


def bound(translit):
    """Approximate bound transcription, after the conventions of the source: da-a-i → tai, pa-iz-zi → paizi,
    LUGAL-uš → LUGALuš. Used for the words that have no form in the source.
    """
    out = []
    translit = unicodedata.normalize("NFC", translit)        # two kinds of 〈 in the source
    for word in re.sub(r"〈〈.*?〉〉|[〈〉⟨⟩𒀹𒑱]", "", translit).replace("(-)", "-~-").split(" "):
        res, before = "", ""
        for s in filter(None, word.split("-")):
            if s == "~":
                kind = "~"
            elif s.strip("x()") == "":
                kind, s = "x", "%"
            elif s == s.lower() and not s[:1].isdigit():
                kind = "low"
                s = re.sub("[₀-₉ₓ+]", "", s).translate(_PLAIN)
                s = re.sub(r"^u([aeiu])\1", r"u\1", s)            # waa
            else:
                kind = "logo"
            if kind == "low" and before == "low" and res:
                a, b = res[-1], s[0]
                if a in "aeiu" and a == b:                        # ša-aš, ma-a
                    s = s[1:]
                elif a == "e" and b == "i" and len(s) > 1:        # e-in
                    s = s[1:]
                elif a == "a" and b == "e":                       # a-ez
                    s = "i" + s[1:]
                if res[-1:] == "z" and s[:1] == "z":
                    s = s[1:]
            elif before and (kind == before or "x" in (kind, before)) and "~" not in (kind, before):
                s = "-" + s                                       # DINGIR-LIM, x-an
            res += s
            before = kind
        if re.match(r"w|[úu]-e", word):
            res = re.sub(r"^u(?=[aei])", "w", res)
        out.append(res)
    return " ".join(out)


def form_query(s):
    """A bound form as scholars write it, in the spelling of the source: anda → anta, paizzi → paizi,
    awan → auan, aniyanzi → anianzi. Capitals and the wildcards * ? stay."""
    s = unicodedata.normalize("NFC", s.strip())
    s = s.translate(str.maketrans("bdgqāēīū", "ptkkaeiu"))      # the source does not write the length of vowels
    s = re.sub(r"z{2,}", "z", s)
    s = re.sub(r"(?<=i)y|y(?=i)", "", s).replace("y", "i")
    s = re.sub(r"^uw(?=a)", "u", s)
    s = re.sub(r"^u(?=[eé])", "w", s)
    return re.sub(r"(?<=u)w|(?<!^)w", lambda m: "" if m.start() and s[m.start() - 1] == "u" else "u", s)


def loose(form):
    """Key that ignores the usual variation in spelling: single and double letters, e and i, w and u."""
    s = fold(form).translate(str.maketrans("bdgqwye", "ptkkuii"))
    return re.sub(r"([a-z])\1+", r"\1", s)


# where in the written word the plene vowel sign stands
PLENE_FIRST, PLENE_MIDDLE, PLENE_LAST, PLENE_UNKNOWN = 1, 2, 4, 8


def plene(translit, lost=None, torn_before=False, torn_after=False):
    """Find plene spellings; return the places of the vowel signs as a sum of PLENE_ constants, 0 if none.

    A plene spelling is a vowel sign next to a syllable with the same vowel (ma-a-an, e-ep-zi, ki-i).

    i before ia is a glide and does not count. lost[k] is true if character k is restored by the editors;
    a restored vowel sign does not count either. torn_before, torn_after: the word is broken off there,
    so the sign at that edge may not have been the first or the last one.
    """
    out = 0
    syl = [(m.start(), fold(m[0]).rstrip("0123456789x")) for m in re.finditer(r"[^\s\-〈〉〈〉⟨⟩?!]+", translit)]
    for k, (pos, s) in enumerate(syl):
        if s not in ("a", "e", "i", "u", "o") or (lost and lost[pos]):
            continue
        before = syl[k - 1][1] if k and translit[pos - 1] != " " else ""
        after = syl[k + 1][1] if k + 1 < len(syl) and " " not in translit[pos:syl[k + 1][0]] else ""
        if not (before.islower() and before[-1] == s
                or after.islower() and after[0] == s and after not in ("ia", "ie", "iu")):
            continue
        left, right = translit[:pos], translit[pos + 1:]
        edge_l = not left.strip(" ?!") or left[-1] == " "
        edge_r = not right.strip(" ?!〉〉⟩") or right.lstrip("?!〉〉⟩")[:1] == " "
        if edge_l and torn_before and not left.strip() or edge_r and torn_after and not right.strip(" ?!〉〉⟩"):
            out |= PLENE_UNKNOWN
        else:
            out |= PLENE_FIRST * edge_l | PLENE_LAST * edge_r | PLENE_MIDDLE * (not edge_l and not edge_r)
    return out
