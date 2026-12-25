"""Words in capitals that TLHdig leaves without the mark of a Sumerogram or Akkadogram: candidates for
hittite_corpus/writing.tsv, printed as its rows. Nothing is written; the editor reads the rows and takes
those that are plainly a slip of the source.

    python3 tools/find_unmarked.py data/corpus.sqlite data/tlhdig.zip

The marks are those of the same spelling marked elsewhere in the corpus, else those of each run of capitals.
A row is 'ok' if TLHdig itself analyses the word as a logogram (the lemma is in capitals) and the marks
were found; else it is a 'draft'. Words without analysis are printed only with --all.
"""
import collections
import re
import sqlite3
import sys
import zipfile

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from hittite_corpus.build import corpus_files, file_key  # noqa: E402
from hittite_corpus.writing import styles  # noqa: E402

SIGN = re.compile(r"[^\s\-.()˽]+")


def capital(sign):
    letters = [c for c in sign if c.isalpha()]
    return len(letters) > 1 and all(c.isupper() for c in letters) and not set(sign) <= set("xX")


def as_marks(html):
    """The HTML of a word -> the word with <sGr> and <aGr>, determinatives and brackets left out."""
    s = re.sub(r"<sup>.*?</sup>|<i class=\"gp\">.*?</i>|<i class=\"ps\">.*?</i>", "", html)
    s = re.sub(r'<b class="([sa])">(.*?)</b>', lambda m: f"<{m[1]}Gr>{m[2]}</{m[1]}Gr>", s)
    s = re.sub(r"</?su[bp]>|[\[\]⸢⸣]", "", s)
    s = re.sub(r"</([sa])Gr><\1Gr>", "", s)          # a bracket inside a logogram divides the mark
    return s if not re.search(r"<(?!/?[sa]Gr>)", s) else None


def unmarked(html):
    """The signs in capitals outside the marks."""
    s = as_marks(html)
    return [x for x in SIGN.findall(re.sub(r"<([sa])Gr>.*?</\1Gr>", " ", s))] if s else []


def by_runs(tr, kind):
    """Mark every run of signs in capitals as the corpus mostly marks that run: 'A-NA É.ŠÀ-ni'."""
    out = ""
    for word in re.split(r"(\s+)", tr):
        bits = re.split(r"([\-.])", word)             # signs and what joins them
        i = 0
        while i < len(bits):
            j = i
            while j < len(bits) and (j % 2 or (any(c.isupper() for c in bits[j]) and not any(c.islower() for c in bits[j]))):
                j += 1
            j -= (j - i) % 2 == 0 and j > i              # a run ends with a sign, not with a hyphen
            run = "".join(bits[i:j])
            c = kind.get(run) if capital(run + "X" if len(run) == 1 else run) or len(bits[i:j]) > 1 else None
            if j > i and c:
                k = c.most_common(1)[0][0]
                out += f"<{k}Gr>{run}</{k}Gr>"
                i = j
            else:
                out += bits[i]
                i += 1
    return out


def main(db_path, zip_path, everything):
    db = sqlite3.connect(db_path)
    files = dict(enumerate(map(file_key, corpus_files(zip_path)), 1))     # the id of a text is its place in the archive
    kind = collections.defaultdict(collections.Counter)      # run of capitals -> how the corpus marks it
    for k, text, n in db.execute("""SELECT g.kind, g.text, count(*) FROM logograms g JOIN logogram_links k
                                    ON k.logogram = g.id WHERE g.kind IN ('a', 's') GROUP BY g.id"""):
        kind[text][k] += n
    spelt = collections.defaultdict(collections.Counter)     # transliteration -> its marked writings
    rows = db.execute("SELECT id, line, translit, html, nread, selected, lang, script, doc FROM words").fetchall()
    cand = []
    for wid, line, tr, html, nread, sel, lang, script, doc in rows:
        m = as_marks(html)
        if not m:
            continue
        if script & 3 and not any(map(capital, unmarked(html))) and (styles(m) or ("",))[0].strip().strip("-") == tr:
            spelt[tr][m.strip().strip("-") if not m.startswith("<") else m.strip()] += 1
        if any(map(capital, unmarked(html))):
            cand.append((wid, line, tr, html, nread, sel, lang, doc))
    nth = collections.Counter()
    order = collections.defaultdict(list)
    for wid, line, tr, *_ in rows:
        order[line, tr].append(wid)
    for wid, line, tr, html, nread, sel, lang, doc in cand:
        if not nread and not everything:
            continue
        lemmas = [r[0] for r in db.execute("SELECT r.lemma FROM links k JOIN readings r ON r.id = k.reading WHERE k.word = ?", (wid,))]
        logogram = any(lemmas) and all(capital(re.sub(r"[=\-].*", "", l) + "X") and l[:1].isupper() for l in lemmas if l)
        marks = None
        for cand_marks, _ in spelt[tr].most_common():
            if (styles(cand_marks) or ("",))[0] == tr:
                marks = cand_marks
                break
        how = "the same spelling is marked so elsewhere"
        if not marks:
            marks = by_runs(tr, kind)
            how = "each logogram is marked so elsewhere"
            if (styles(marks) or ("",))[0] != tr:
                marks, how = "?", "no marks found"
        label, = db.execute("SELECT label FROM lines WHERE id = ?", (line,)).fetchone()
        n = order[line, tr].index(wid) + 1
        status = "ok" if logogram and marks != "?" else "draft"
        note = ("TLHdig analyses the word as " + ", ".join(sorted(set(filter(None, lemmas)))[:3]) if lemmas else "no analysis in TLHdig") + "; " + how
        print("\t".join([status, files[doc], label, tr, str(n) if n > 1 else "", marks, note, lang, "sel" if sel else ""]))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--all"]
    main(args[0], args[1], "--all" in sys.argv)
