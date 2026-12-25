#!/usr/bin/env python3
"""Make hittite_corpus/chd.tsv: on which page of the Chicago Hittite Dictionary a word begins.

    python3 tools/learn_chd.py FOLDER        (needs PyMuPDF: pip install pymupdf)

FOLDER holds chd_l-n.pdf, chd_p.pdf and chd_s.pdf from https://isac.uchicago.edu. Only headwords and page
numbers are taken. Volumes P and Š have a text layer in old fonts (ß or å is š there). Volume L-N is a scan
whose recognised text has lost the diacritics (balzai, mabban), so its headwords are identified with lemmas of
the corpus; data/corpus.sqlite must exist. Run again only if the volumes change.
"""
import collections
import os
import re
import sqlite3
import sys

import pymupdf

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from hittite_corpus.dictionary import CHD_PARTS, is_logogram, lists_of, variants  # noqa: E402
from hittite_corpus.morph import fold, loose  # noqa: E402

S_FONT = {"\u2126": "ā", "\u03a9": "ā", "å": "š", "æ": "ḫ", "Å": "Š", "Æ": "Ḫ", "Ë": "ē", "Ï": "ī", "„": "ū", "›": "₄", "‡": "₇", "¬": "", "˚": "", "∂": "D"}
P_FONT = {**S_FONT, "ß": "š", "˙": "ḫ", "Í": "Š", "Ó": "Ḫ", "®": "ī", "Š": "Í"}
#          file, first PDF page of the dictionary, PDF page minus printed page, font
CLEAN = (("p", "chd_p.pdf", 33, 32, P_FONT), ("s", "chd_s.pdf", 45, 44, S_FONT))
# what follows a headword: part of speech, "see", an explanation in brackets
STOP = re.compile(r"(?:\s|^)(?:- )?(?:n\.|v\.|v;|n;|adj\.?|adv\.?|iter\.|interj|part\.|partic|conj|pron|encl|postpos|prev|num|see\b|Hurr|Luw|"
                  r"denom|gen\.|Akk|poss|abbrev|local|quot|indef|neg|dem|rel|com\.|neut|f\.|m\.|or\b|to\b|w\.|and B|as\b|from\b|"
                  r"\(|[“‘]|[0-9]\.)|;|1\.|[,\s]*$")


def spans(page):
    for b in page.get_text("dict")["blocks"]:
        for line in b.get("lines", []):
            s = [x for x in line["spans"] if x["text"].strip()]
            if s:
                yield line["bbox"], max(x["bbox"][3] for x in s), s


def clean_volume(path, first, offset, font):
    """[(printed page, headword, part of speech, "see" headword)]: headwords are set in bold, size 12."""
    doc, raw = pymupdf.open(path), []
    for n in range(first - 1, doc.page_count):
        middle, prev = doc[n].rect.width / 2, None
        lines = [x for x in spans(doc[n]) if any(abs(s["size"] - 12) < .3 for s in x[2])]
        lines.sort(key=lambda x: ((x[0][0] + x[0][2]) / 2 > middle + 6, x[1]))
        for box, y, s in lines:
            t = "".join("*" + x["text"] + "*" if x["flags"] & 16 else x["text"] for x in s)
            if prev and abs(prev[0] - box[0]) < 40 and 0 <= y - prev[1] < 17:
                old = raw[-1][1].rstrip("*")
                raw[-1][1] = old[:-1] + t.lstrip("*") if old.endswith("~") else raw[-1][1] + " " + t
            else:
                raw.append([n + 1 - offset, t])
            prev = (box[0], y)
    out = []
    for page, t in raw:
        t = t.replace("**", "")
        t = re.sub(r"\*([^*\sA-Za-z0-9]{1,5}|\([a-z]{1,3}\)|[a-zA-Z]{1,2})\*", r"\1", t)
        m = re.match(r"^(\[?[^*A-Za-z]{0,4})\*([^*]+)\*", t)
        if not m or re.match(r"^[a-z0-9]+[.']{1,2}\s*", m[2]):
            continue
        bold = m[1] + m[2]
        stop = STOP.search(bold, 1)
        rest = re.sub(r"\s+", " ", ((bold[stop.start():] if stop else "") + " " + t[m.end():]).replace("*", "")).strip(" -")
        head = decode(bold[:stop.start()] if stop else bold, font)
        if re.search(r"-?\s[a-z] \d|^inst$|…|\[|\?a", head) or not rest or rest[0] == "[":
            continue                                          # subheadings, fragments
        see = re.match(r"^(?:[vn]\.\s*)?\(?see (?:also )?(?:s\.v\. )?([^.;]+)", rest)
        pos = re.match(r"^(?:\([^)]*\)\s*)?(?:(?:Hurr|Luw|denom|iter|Hurrian|Luwian)\.?\s*)*(v\b|n\b|adj|adv|conj|part|interj|pron|postpos|prev)", rest)
        out.append((page, head, pos[1] if pos else "", decode(see[1], font) if see else ""))
    return out


def decode(s, font):
    s = re.sub(r"(.)¢", lambda m: {"a": "ā", "e": "ē", "i": "ī", "u": "ū"}.get(m[1], m[1]), s)
    s = "".join(font.get(c, c) for c in s)
    return re.sub(r"\s+", " ", re.sub(r"(?<=[-a-zšḫ])([A-D])$", r" \1", s)).strip(" ,:")


# ---------------------------------------------------------------- the scan, L-N
L_FIRST, L_OFFSET = 29, 28
# checked by eye: headwords the program cannot read on the scan: lemma of the corpus -> printed page
BY_EYE = {"le": 55, "lukkatta": 76, "lukkatti": 76, "lukatti": 76, "meḫ=ur": 239, "neku=t-": 434,
          "nepiš=a-": 448, "nepiš=ant-": 448, "naḫšar=nu-": 346, "ni=": 425, "ni": 425,
          "nī": None, "man=an": None, "nat=a/i-": None}         # None: the match is wrong
# lemmas of the corpus that stand under another headword
EXTRA = {"p": [(273, "parna-", "n", "per, parn-")]}
# the first pages of the letters M and N: a match outside its letter is a misreading
LETTERS = {"l": (1, 91), "m": (91, 338), "n": (338, 478)}


def scan_key(s, g="k"):
    """The scan has b or h for ḫ, and g, 9, 6, § for š."""
    s = re.sub(r"[§96$]", "s", fold(s).lower()).replace("g", g)
    return re.sub(r"(.)\1+", r"\1", re.sub("[bh]", "h", s).translate(str.maketrans("dywe", "tiui")))


def scan_volume(path, lemmas):
    """[(page, lemma)] for the lemmas of the corpus whose headword is found."""
    doc, heads, tops = pymupdf.open(path), collections.defaultdict(set), collections.defaultdict(set)
    refs = collections.defaultdict(set)                       # "lukka- v.; see lukki/a-"
    for n in range(L_FIRST - 1, doc.page_count):
        page = n + 1 - L_OFFSET
        for box, y, s in spans(doc[n]):
            t = "".join(x["text"] for x in s).strip()
            if not s[0]["flags"] & 16:
                continue
            if y < 96:                                        # running head: first and last word of the page
                tops[page].add(re.sub(r"(?<=[-.a-zA-Z]),? .*$", "", t))
            elif max(x["size"] for x in s[:2]) >= 10.2 and (60 <= box[0] <= 92 or 278 <= box[0] <= 312):
                stop = STOP.search(t, 1)
                h = t[:stop.start()] if stop else t
                if len(h) < 50 and (stop and stop[0].strip(" ,") or re.search(r"[-,]\s*[A-D]?$", h)):
                    (refs if re.search(r"\bsee\b", t[len(h):]) else heads)[page].add(h.strip())
    found = {}
    for source in (heads, tops, refs):
        index = collections.defaultdict(list)
        for page, hs in sorted(source.items()):
            for h in hs:
                h = re.sub(r"^(?:\(?[A-Z/():'?]{2,}\)?)+(?=[a-z(])|^[:*(\[' ]+(?=[a-z])", "", re.sub(r"\(:\)", "", h))
                for v in variants(re.sub(r"\s+[A-D]?$", "", h)):
                    for g in "ks":
                        if page not in index[scan_key(v, g)]:
                            index[scan_key(v, g)].append(page)
        for lemma in lemmas:
            if lemma not in found:
                pages = {p for v in variants(lemma) for p in index.get(scan_key(v), ())}
                a, b = LETTERS[lemma[0]]
                pages = sorted(p for p in pages if a <= p <= b)
                if pages:
                    # an entry may have namesakes (nakki- A, B), but running heads repeat the same one
                    found[lemma] = pages if source is heads else pages[:1]
    return found


def corpus_lemmas():
    db = sqlite3.connect(os.path.join(HERE, "data", "corpus.sqlite"))
    n = collections.Counter()
    for lemma, tag, det, c in db.execute("""SELECT r.lemma, r.tag, r.det, count(*) FROM readings r JOIN links_all l ON l.kind <> 1 AND l.reading=r.id
                                            WHERE r.lemma GLOB '[lmn]*' GROUP BY 1, 2, 3"""):
        if not is_logogram(lemma) and lists_of(lemma, tag, det) == ("hit",):
            n[lemma] += c
    return n


def resolve(rows):
    """'paḫḫaš- see paḫš-' gets the page of paḫš-."""
    pages = {}
    for page, head, pos, see in rows:
        if not see:
            for part in re.split(CHD_PARTS, head):
                pages.setdefault(loose(re.sub(r"^[^a-zšḫ]+|\s[A-D]$", "", part)), (page, head, pos))
    out, seen = [], set()
    for page, head, pos, see in rows:
        to = pages.get(loose(re.sub(r"^[^a-zšḫ]+|\s([A-D].*|and .*|[a-d]|[vn]|adj|adv)$", "", re.split(r",\s*|(?<=-)/| and ", see)[0]))) if see else None
        row = (to[0] if to else page, head, to[2] if to else pos, to[1] if to else "")
        if row not in seen:
            seen.add(row)
            out.append(row)
    return out


def main(folder):
    lemmas = corpus_lemmas()
    found = scan_volume(os.path.join(folder, "chd_l-n.pdf"), lemmas)
    found.update({k: [v] if v else [] for k, v in BY_EYE.items()})
    rows = []
    for lemma, pages in found.items():
        rows += [("l-n", p, lemma.replace("=", ""), "", "") for p in pages]
    rows = sorted(set(rows), key=lambda r: (r[1], loose(r[2]), r[2]))
    for vol, name, first, offset, font in CLEAN:
        rows += [(vol, *r) for r in EXTRA.get(vol, [])] + [(vol, *r) for r in resolve(clean_volume(os.path.join(folder, name), first, offset, font))]
    if "-v" in sys.argv:
        print("\n".join(f"{n}\t{k}\t{found.get(k)}" for k, n in lemmas.most_common()))
        return
    with open(os.path.join(HERE, "hittite_corpus", "chd.tsv"), "w", encoding="utf-8") as f:
        f.write("# volume, printed page, headword, part of speech, main entry (made by tools/learn_chd.py)\n")
        f.writelines("\t".join(map(str, r)) + "\n" for r in rows)
    print(len(rows), collections.Counter(r[0] for r in rows))


if __name__ == "__main__":
    main(sys.argv[1])
