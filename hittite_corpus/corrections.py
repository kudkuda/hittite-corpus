"""Our corrections to the analyses of TLHdig: corrections.tsv, laid over the corpus when the database is built.

A correction gives one word a full analysis where the corpus has none or a wrong one. The archive of TLHdig
is not changed. Each row names the word and what the corpus has there, so that a correction is never applied
to another word after a new edition of the corpus: such rows are reported and left out.

Columns, separated by tabs:
    status    ok: approved by the editor, applied;  draft: applied only by 'setup --drafts'
    file      folder and file of TLHdig without '.xml': CTH 3_XML_TLH/KBo 22.2
    line      the line as the search page shows it: Vs. 17
    word      the transliteration without determinatives, as in the table 'words': DUMU.MUNUS-ŠA
    n         which such word of the line, if there are several; 1 if empty
    was       the first analysis of the corpus as lemma@meaning@tag; empty if the corpus has none
    analysis  ours, written as TLHdig writes its records: lemma@meaning@tag@class@determinative += clitics@tags@@
    note      why

The analyses chosen for a whole text from its edition are rows of the same kind. They are kept apart, one file
a text, in the folder readings/, and are read together with corrections.tsv.
"""
import collections
import glob
import json
import os

from .morph import readings

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "corrections.tsv")
READINGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "readings")
COLUMNS = ("status", "file", "line", "word", "n", "was", "analysis", "note")
Correction = collections.namedtuple("Correction", COLUMNS)


def read(path=None, drafts=False):
    """{file: [Correction]}: the approved rows, with drafts=True the drafts too.

    Without a path: corrections.tsv and every file of readings/."""
    out = collections.defaultdict(list)
    more = sorted(glob.glob(os.path.join(READINGS, "*.tsv"))) if path is None else []
    for one in [path or PATH] + more:
        if os.path.exists(one):
            _read(one, drafts, out)
    return out


def _read(path, drafts, out):
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            if not line.strip() or line.startswith("#"):
                continue
            cells = [x.strip() for x in line.rstrip("\n").split("\t")]
            c = Correction(*(cells + [""] * len(COLUMNS))[:len(COLUMNS)])
            if c.status not in ("ok", "draft") or not (c.file and c.line and c.word and c.analysis):
                raise ValueError(f"{path}, line {i}: status, file, line, word and analysis are needed")
            if not readings({1: c.analysis}, "")[0]:
                raise ValueError(f"{path}, line {i}: the analysis cannot be read: {c.analysis}")
            if c.status == "ok" or drafts:
                out[c.file].append(c)


def source(word):
    """The readings of TLHdig: those of a word without analysis may be copied by us, see parse.transfer()"""
    if word.get("copied"):                       # candidates of the same spelling elsewhere: TLHdig has none here
        return []
    return word["readings"]


def first(word):
    """The first analysis of a word as the column 'was' has it."""
    return "@".join(source(word)[0][:3]) if source(word) else ""


def apply(todo, labels, words):
    """Give the words of one file our analyses. labels: the shown label of each line.

    Returns ({index of the word: (status, what the corpus had, note)}, [rows that fit no word]).
    """
    done, lost = {}, []
    for c in todo:
        here = [i for i, w in enumerate(words) if labels[w["line"]] == c.line and w["translit"] == c.word]
        n = int(c.n or 1)
        if len(here) < n or first(words[here[n - 1]]) != c.was or here[n - 1] in done:
            lost.append(c)
            continue
        w = words[here[n - 1]]
        done[here[n - 1]] = (c.status, json.dumps([[r.lemma, r.gloss, r.tag, r.cltag] for r in source(w)[:20]],
                                                  ensure_ascii=False), c.note)
        w["readings"], w["selected"] = readings({1: c.analysis}, "")[0], True
    return done, lost
