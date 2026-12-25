"""Our marks of Sumerograms and Akkadograms that TLHdig left unmarked: writing.tsv, laid over the corpus
when the database is built.

TLHdig marks a Sumerogram with <sGr> and an Akkadogram with <aGr>. In some words the mark is missing: the word
is in capitals, and often TLHdig itself analyses it as a logogram (LUGAL-uš in KBo 49.95, 2′). Such a word would
count as written syllabically. A row here says how the word is to be marked. The archive of TLHdig is not changed.
Each row names the word; if a later edition of the corpus has marked it or has another word there, the row is
not applied and 'setup' reports it.

Columns, separated by tabs:
    status    ok: applied;  draft: applied only by 'setup --drafts'
    file      folder and file of TLHdig without '.xml': CTH 832_XML_TLH/KBo 49.95
    line      the line as the search page shows it: 2′
    word      the transliteration without determinatives, as in the table 'words': LUGAL-uš
    n         which such word of the line, if there are several; 1 if empty
    writing   the same word with the marks, as TLHdig would write it: <sGr>LUGAL</sGr>-uš, <aGr>A-NA</aGr>
    note      why
"""
import collections
import os
import re

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "writing.tsv")
COLUMNS = ("status", "file", "line", "word", "n", "writing", "note")
Mark = collections.namedtuple("Mark", COLUMNS)
_SPAN = re.compile(r"<(sGr|aGr)>(.*?)</\1>|([^<]+)", re.S)


def styles(writing):
    """'<sGr>LUGAL</sGr>-uš' -> ('LUGAL-uš', 'sssss   '): the text and the kind of each character, or None."""
    text = kinds = ""
    for tag, marked, plain in _SPAN.findall(writing):
        s = marked if tag else plain
        text += s
        kinds += (tag[0] if tag else " ") * len(s)
    if re.sub(_SPAN, "", writing) or "<" in text or not kinds.strip():
        return None
    return text, kinds


def read(path=PATH, drafts=False):
    """{file: [Mark]}: the approved rows, with drafts=True the drafts too."""
    out = collections.defaultdict(list)
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            if not line.strip() or line.startswith("#"):
                continue
            cells = [x.strip() for x in line.rstrip("\n").split("\t")]
            m = Mark(*(cells + [""] * len(COLUMNS))[:len(COLUMNS)])
            if m.status not in ("ok", "draft") or not (m.file and m.line and m.word and m.writing):
                raise ValueError(f"{path}, line {i}: status, file, line, word and writing are needed")
            if (styles(m.writing) or ("",))[0] != m.word:
                raise ValueError(f"{path}, line {i}: the writing is not the word with marks: {m.writing}")
            if m.status == "ok" or drafts:
                out[m.file].append(m)
    return out


def spelling(parts):
    """The parts of a word that make its transliteration, determinatives aside: [(index of the part, text)]."""
    return [(i, p[1]) for i, p in enumerate(parts) if p[0] == "s" or (p[0] == "t" and p[2] != "d")]


def translit(parts):
    """As the table 'words' has it; see Reader.render() and Reader.word() in parse.py."""
    return "".join(s for _, s in spelling(parts)).strip().strip("-") or \
        "".join(p[1] for p in parts if p[0] in "smt").strip()


def mark(parts, writing):
    """The parts of a word with our marks, or None if the row does not fit: another word, or no unmarked
    text where the row has a mark."""
    text, kinds = styles(writing)
    whole = "".join(s for _, s in spelling(parts))
    at = whole.find(text)
    if at < 0 or whole.strip().strip("-") != text:
        return None
    kinds = " " * at + kinds + " " * (len(whole) - at - len(text))
    out, pos, done = list(parts), 0, False
    new = {}
    for i, s in spelling(parts):
        want, pos = kinds[pos:pos + len(s)], pos + len(s)
        if parts[i][0] != "t" or parts[i][2] or not want.strip():
            continue                             # marked in the corpus already, or nothing to mark here
        runs = []
        for c, k in zip(s, want):
            if runs and runs[-1][2] == k.strip():
                runs[-1] = ("t", runs[-1][1] + c, k.strip())
            else:
                runs.append(("t", c, k.strip()))
        new[i], done = runs, True
    if not done:
        return None
    return [q for i, p in enumerate(out) for q in new.get(i, [p])]
