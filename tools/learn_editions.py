#!/usr/bin/env python3
"""Make hittite_corpus/editions.jsonl from the online critical editions of the Hethitologie-Portal Mainz.

    python3 tools/learn_editions.py CACHE_DIR

Translations are taken only from the series published under CC BY-SA 4.0 (festival rituals, divination and letters,
laws). Of the others (prayers, incantation rituals, myths, treaties, annals), which state no licence, only the list
of tablets and the address are kept, so that the program can link to them.
Pages are kept in CACHE_DIR and fetched once, with a pause between the requests.
"""
import collections
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from hittite_corpus.editions import LICENCE, key  # noqa: E402

BASE = "https://hethport.net/"
FREE = ("chil", "festrit", "hdivt")
OTHER = ("gebet", "myth", "svh", "ke", "besrit")


def get(cache, path):
    """A page of the portal, from the cache if it is there."""
    path = html.unescape(path).replace(" ", "%20")
    name = os.path.join(cache, re.sub(r"[^\w.=%-]+", "_", path) + ".html")
    if not os.path.exists(name):
        req = urllib.request.Request(BASE + urllib.parse.quote(path, safe="/?&=%"), headers={"User-Agent": "hittite-corpus"})
        with urllib.request.urlopen(req, timeout=120) as r, open(name + ".part", "wb") as f:
            f.write(r.read())
        os.replace(name + ".part", name)
        time.sleep(0.5)
    with open(name, encoding="utf-8", errors="replace") as f:
        return f.read()


def text(s):
    s = re.sub(r"(?s)<a name='fnob.*?</a>|<a[^>]*href='#fn.*?</a>|<span class='FnAnc.*?</span>", "", s)
    s = html.unescape(re.sub(r"<[^>]+>", "", s)).replace("\u2011", "-")
    return re.sub(r"\s+", " ", s).strip()


def score(page):
    """(translations, lines) of a score page: {n: (language, text)}, {(tablet, line): [[n, key of the words]]}"""
    kola, lines, n = {}, collections.defaultdict(list), None
    label = None
    for row in re.split(r"<tr>", page):
        if "class='clnr" not in row:
            continue
        master = re.search(r"class='clnr[^>]*>\s*<a name='clid(\d+)'", row)
        if master:
            n = int(master[1])
            m = re.search(r"(?s)<p class='AOTranslat-(\w*)'>(.*?)</p>", row)
            if m and re.search(r"[^\W\d_]{2}", text(m[2])):
                kola[n] = (m[1].lower(), text(m[2]))
            continue
        if n is None:
            continue
        body = re.sub(r"(?s)<span class='ttp3(?:text|grau)'>.*?</span>|<a name='fnob.*?</a>", "", row)
        body = re.search(r"(?s)<p class='AOTextline.*", body)
        # each piece starts with the address of a line: tablet and label
        pieces = re.split(r"(?s)<span class='AOLineNrExpl'.*?\?d=(.*?)&(?:amp;)?o=.*?lang=\w*#(.*?)&quot;.*?</a></span>", body[0] if body else "")
        for i in range(1, len(pieces), 3):
            label = (urllib.parse.unquote(urllib.parse.unquote(pieces[i])), html.unescape(pieces[i + 1]).strip())
            k = key(html.unescape(re.sub(r"<[^>]+>", "", pieces[i + 2])))
            if k:
                lines[label].append([n, k])
    return kola, lines


def misplaced(kola, lines):
    """Kola whose translation belongs elsewhere. In CTH 561.1 a stretch of translations is shifted on the portal itself;
    it can be seen from the numbers they begin with, which are not in the Hittite text: '9 Favorable.'"""
    hittite = collections.defaultdict(str)
    for ws in lines.values():
        for n, k in ws:
            hittite[n] += k
    bad = [n for n, (_, t) in kola.items() for m in [re.match(r"(\d+) ", t)] if m and n in hittite and m[1] not in hittite[n]]
    return set(range(min(bad), max(bad) + 1)) if len(bad) > 5 else set(bad)


def citation(page):
    m = re.search(r"(?s)Citatio:\s*</span>(.*?)</span>", page)
    return text(m[1]) if m else ""


def free_editions(cache):
    for series in FREE:
        index = get(cache, f"txhet_{series}/textindex.php?lang=DE")
        done = set()
        for link in re.findall(r"intro\.php\?[^'\"]+", index):
            intro = get(cache, f"txhet_{series}/{link}")
            found = re.findall(r"(?:partitur|translatio)\.php\?xst=([^&'\"#]+)", intro)
            for xst in sorted({urllib.parse.unquote(x) for x in found} - done):
                done.add(xst)
                lang = "" if series == "chil" else "DE"
                args = f"xst={xst}&lang={lang}".replace(" ", "%20")
                page = get(cache, f"txhet_{series}/partitur.php?{args}")
                kola, lines = score(page)
                for n in misplaced(kola, lines):
                    kola.pop(n, None)
                if not kola or not lines:
                    continue
                if "creativecommons.org/licenses/by-sa/4.0" not in page:
                    sys.exit(f"{series} {xst}: no licence on the page")
                used = {n for ws in lines.values() for n, _ in ws}
                yield dict(cth=xst.replace("CTH ", ""), url=f"{BASE}txhet_{series}/partitur.php?{args}", cite=citation(page),
                           lang=collections.Counter(x for x, _ in kola.values()).most_common(1)[0][0],
                           kola=[[n, t] for n, (_, t) in sorted(kola.items()) if n in used],
                           lines=[[d, l, [w for w in ws if w[0] in kola]] for (d, l), ws in lines.items()
                                  if any(w[0] in kola for w in ws)])


def other_editions(cache):
    for series in OTHER:
        for link in re.findall(r"(?i)href=['\"](intro\.php\?[^'\"]+)", get(cache, f"txhet_{series}/textindex.php")):
            link = html.unescape(link)
            page = get(cache, f"txhet_{series}/{link}")
            tablets = {text(x).strip(" +()") for x in re.findall(r'(?s)<span class="AOTxtPubl">(.*?)</span>', page)} - {""}
            xst = re.search(r"xst=CTH ([^&]+)", link)
            if tablets and xst and "translatio.php" in page:
                yield dict(cth=xst[1], url=BASE + f"txhet_{series}/" + link.replace("intro.php", "translatio.php").replace(" ", "%20"),
                           cite=citation(page), tablets=sorted(tablets))


if __name__ == "__main__":
    n = collections.Counter()
    out = os.path.join(HERE, "hittite_corpus", "editions.jsonl")
    with open(out + ".part", "w", encoding="utf-8") as f:
        f.write(json.dumps({"source": BASE, "licence": LICENCE, "made": time.strftime("%Y-%m-%d")}) + "\n")
        for e in (*free_editions(sys.argv[1]), *other_editions(sys.argv[1])):
            f.write(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n")
            n["translated" if "kola" in e else "linked"] += 1
            n["kola"] += len(e.get("kola", ()))
    os.replace(out + ".part", out)
    print(dict(n))
