"""Cuneiform signs of a word.

TLHdig gives every line in cuneiform (attribute "cu"), but does not say which signs belong to which word.
signs.tsv says which sign or signs stand for each reading; tools/learn_signs.py derives it from those lines.
"""
import collections
import itertools
import os
import re
from unicodedata import name, normalize

LOST = "▒"                                   # an illegible or unknown sign
_SEP = re.compile(r"[\s\-.+˽=()/:]+")
_JUNK = re.compile(r"[〈〉⟨⟩?!*\[\]⸢⸣_\"“”{}¬°]")
_BREVE = str.maketrans("hH", "ḫḪ")              # there is no plain h; "hi" in the source is a slip for "ḫi"
_SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
_CUNEI = re.compile(r"[\U00012000-\U0001254f]")
_WEDGE = re.compile("([𒑱𒀹])")                  # the mark before glosses, a sign of its own
_TENS = {1: "𒌋", 2: "𒌋𒌋", 3: "𒌍"}


def tokens(parts, deleted=False):
    """Parts of a word -> [(reading, is the sign restored, style)]; reading "" stands for a lost sign.

    Style: "" syllabic, s Sumerogram, a Akkadogram, d determinative, n number.
    """
    out, cur, alive, style = [], "", False, None

    def close():
        nonlocal cur, alive
        t = _JUNK.sub("", cur).translate(_BREVE)
        if t:
            out.append(("" if "…" in t or re.fullmatch("[xX]+", t) else t, not alive, style or ""))
        cur, alive = "", False

    for p in parts:
        if p[0] == "b":
            deleted = {"del_in": True, "del_fin": False}.get(p[1], deleted)
        elif p[0] == "g":
            close()
            if not out or out[-1][0]:
                out.append(("", True, ""))
        elif p[0] in "ts":
            st = p[2] if p[0] == "t" else style
            if st != style:
                close()
            style = st
            for piece in re.split(f"({_SEP.pattern})", normalize("NFC", p[1])):
                if _SEP.fullmatch(piece):
                    close()
                    continue
                for bit in re.split(_WEDGE, piece):
                    if not bit:
                        continue
                    if re.fullmatch(_WEDGE, bit):
                        close()
                    cur += bit
                    alive = alive or not deleted
                    if re.fullmatch(_WEDGE, bit):
                        close()
    close()
    return out


class Table:
    def __init__(self, path=os.path.join(os.path.dirname(os.path.abspath(__file__)), "signs.tsv")):
        self.signs, self.count = {}, {}
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.startswith("#"):
                    continue
                reading, signs, n = line.rstrip("\n").split("\t")
                self.signs[reading], self.count[reading] = signs, int(n)
        self.known = set("".join(self.signs.values()))
        self.loose = collections.defaultdict(list)
        for r in sorted(self.signs, key=lambda r: -self.count[r]):
            self.loose[self._fold(r)].append(r)

    @staticmethod
    def _fold(s):
        s = normalize("NFD", s.lower().replace("ḫ", "h"))
        return re.sub(r"[̀-ͯ]", "", s).translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))

    def of(self, reading):
        """Signs of a reading, or LOST."""
        s = self.signs.get(reading)
        if s is None and re.fullmatch(r"[123]\d", reading):
            unit = self.signs.get(reading[1], "") if reading[1] != "0" else ""
            s = _TENS[int(reading[0])] + unit
        return s or LOST

    def word(self, parts, deleted=False):
        """-> (all the signs, the same with the restored signs replaced by LOST, the readings "style:reading ...")"""
        tt = [(self.of(t) if t else LOST, lost, f"{st}:{t}") for t, lost, st in tokens(parts, deleted)]
        return ("".join(s for s, _, _ in tt), "".join(LOST * len(s) if lost else s for s, lost, _ in tt),
                " ".join(r for _, _, r in tt))

    def _plain(self, r):
        """Na, as names are written, is na."""
        low = r.lower()
        return low if r[:1].isupper() and r[1:] and r[1:].islower() and low in self.signs else r

    def all(self):
        """Every sign for the list in the search page: [sign, occurrences, main readings, all readings to filter by]"""
        n, every = collections.Counter(), collections.defaultdict(list)
        for r, s in sorted(self.signs.items(), key=lambda x: -self.count[x[0]]):
            for c in set(s):
                n[c] += self.count[r] * s.count(c)
                if s == c:
                    every[c].append(self._fold(r))
        # a sign known only as a part of longer writings is named after them: UGA
        return [[c, k, self.readings(c), " ".join(dict.fromkeys(every[c])) or " ".join(
            self._fold(r) for r, s in self.signs.items() if c in s)] for c, k in n.most_common()]

    def occurrences(self, cu, readings, alts):
        """How the signs looked for are read in a word: "d:D", or "na-at" for several signs in a row."""
        spans, pos = [], 0
        for x in readings.split(" "):
            st, r = x.split(":", 1)
            n = len(self.of(r)) if r else 1
            spans.append((pos, pos + n, st, r))
            pos += n
        found = set()                             # the sign may occur twice in one reading: 2 is written 1+1
        for a in alts:
            i = cu.find(a)
            while i >= 0:
                found.add(tuple(k for k, (b, e, _, _) in enumerate(spans) if b < i + len(a) and e > i))
                i = cu.find(a, i + 1)
        for ks in sorted(found):
            if len(ks) == 1:
                yield f"{spans[ks[0]][2]}:{self._plain(spans[ks[0]][3])}"
            else:
                yield ":" + "-".join(f"{{{r}}}" if st == "d" else self._plain(r) for _, _, st, r in (spans[k] for k in ks))

    def _lookup(self, reading):
        """Signs for a reading typed by the user; several if it is ambiguous without its diacritics."""
        if re.search(r"[^\W\d]", reading):
            reading = reading.translate(_SUB).translate(_BREVE)
        for r in (reading, reading.lower(), reading.upper()):
            s = self.of(r)
            if s != LOST:
                return [s]
        return list(dict.fromkeys(self.signs[r] for r in self.loose.get(self._fold(reading), [])))[:12]

    def resolve(self, text):
        """What the user typed, signs or readings -> sequences of signs to look for."""
        text = normalize("NFC", text).strip()
        if _CUNEI.search(text):
            out = ""
            for c in re.sub(_SEP, "", text):
                if c not in self.known and _CUNEI.match(c):
                    # TLHdig writes some signs with another code: KU is U+12089 there, not U+121AA
                    n = name(c, "").replace("CUNEIFORM SIGN ", "")
                    n = re.sub(r"(\d)", lambda m: "₀₁₂₃₄₅₆₇₈₉"[int(m[1])], n.replace("SH", "Š").replace("H", "Ḫ"))
                    c = self.signs.get(n, c)
                out += c
            return [out]
        pieces = [self._lookup(p) for p in _SEP.split(text) if p]
        if not pieces or not all(pieces):
            return []
        return ["".join(x) for x in itertools.islice(itertools.product(*pieces), 40)]

    def describe(self, text):
        """For the hint under the field: every sequence with the readings of its signs."""
        return [dict(signs=s, readings=[[c, self.readings(c)] for c in dict.fromkeys(s)]) for s in self.resolve(text)]

    def readings(self, sign):
        n = collections.Counter()
        for r, s in self.signs.items():
            if s == sign:
                n[self._plain(r)] += self.count[r]
        return [r for r, c in n.most_common(9) if c >= 5] or [r for r, _ in n.most_common(3)] or [
            f"({r})" for r, s in self.signs.items() if sign in s][:3]
