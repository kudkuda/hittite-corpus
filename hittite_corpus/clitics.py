"""Enclitic chains: what an element of a chain is, and whether a chain fits a query."""
import re
from functools import lru_cache

MODES = ("order", "adjacent", "whole", "any")
WACKERNAGEL = {"CNJctr", "IRR", "QUOT", "REFL"}
_TYPOS = {"OPBk": "OBPk", "OBPšt": "OBPst"}


@lru_cache(4096)
def kinds(element):
    """Names of all choices and groups an element belongs to:

    'PPRO.3SG.C.ACC' -> ANY, WACK, PPRO, PPRO:ACC, PPRO:3SG.C.ACC
    """
    out = {"ANY"}
    element = re.sub(r"^(LUW|PAL|HITT)\.", "", element)
    head = element.split(".")[0]
    head = _TYPOS.get(head, head)
    person = re.search(r"[123](?:SG|PL)", element)
    if head.startswith("OBP"):
        out |= {"WACK", "OBP", head}
    elif head in WACKERNAGEL:
        out |= {"WACK", head}
    elif head.startswith(("PPRO", "PRO3")):
        out |= {"WACK", "PPRO"}
        gender = re.search(r"\.([CN])(?=\.|$)", element)
        for case, tag in (("NOM", r"NOM"), ("ACC", r"ACC"), ("DAT", r"DAT|D/L")):
            if re.search(tag, element):
                out.add("PPRO:" + case)
                if person:
                    g = "." + gender[1] if gender and case != "DAT" else ""
                    out.add(f"PPRO:{person[0]}{g}.{case}")
    elif head == "POSS":
        out.add("POSS")
        if person:
            out.add("POSS:" + person[0])
    else:
        out.add(head)                      # CNJadd, FOC, CNJdisj ...
    return frozenset(out)


def chains(tag, cltag):
    """Enclitic chains of a reading. Some enclitics are written inside the tag: 'bei:ADV=POSS.3SG.D/L'."""
    tail = cltag.split("=")
    for variant in tag.split("||"):
        yield [x for x in (e.strip(" .{}") for e in variant.split("=")[1:] + tail) if x]


def fits(chain, slots, mode):
    """slots: for each enclitic of the query, the set of admitted kinds."""
    ks = [kinds(e) for e in chain]
    n = len(slots)
    if mode == "whole":
        return len(ks) == n and all(k & s for k, s in zip(ks, slots))
    if mode == "adjacent":
        return any(all(k & s for k, s in zip(ks[i:], slots)) for i in range(len(ks) - n + 1))
    if mode == "order":
        i = 0
        for k in ks:
            if i < n and k & slots[i]:
                i += 1
        return i == n
    return _assign(ks, slots)


def _assign(ks, slots):
    """Any order: every enclitic of the query has an element of its own."""
    if not slots:
        return True
    return any(k & slots[0] and _assign(ks[:i] + ks[i + 1:], slots[1:]) for i, k in enumerate(ks))


@lru_cache(200000)
def reading_fits(tag, cltag, query):
    """SQL function; query: 'mode|A,B|C'"""
    mode, *slots = query.split("|")
    slots = [frozenset(s.split(",")) for s in slots]
    return any(fits(c, slots, mode) for c in chains(tag, cltag))
