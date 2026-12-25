"""Log of the queries of a public site: when, what was asked for, how many hits there were,
how long the answer took and what went wrong.

It says nothing about the visitor. One file a month, one query a line (JSON), time in UTC.
"""
import collections
import datetime
import glob
import json
import os
import sys
import threading
import traceback

KINDS = {"/api/search": "search", "/api/stats": "stats", "/api/export": "export",
         "/api/document": "document", "/api/dictionaries": "dictionary"}
OPENED = {"document", "dictionary"}             # which text or word it was is written only if it failed
HERE = os.path.dirname(os.path.abspath(__file__))
VIEW = {"page", "seed", "order", "context", "levels", "restore"}    # another look at the same query


def prune(x):
    """Without the fields that are left empty: the page sends all of them."""
    if isinstance(x, list):
        return [prune(v) for v in x]
    if not isinstance(x, dict):
        return x
    out = {k: prune(v) for k, v in x.items()}
    if isinstance(out.get("clitics"), dict) and not out["clitics"].get("slots"):
        del out["clitics"]
    return {k: v for k, v in out.items() if v is not None and v is not False and v != "" and v != [] and v != {}}


def place(e):
    """A mistake of the program in one line: KeyError: 'x' (search.py:312 hits)"""
    frames = traceback.extract_tb(e.__traceback__)
    ours = [f for f in frames if os.path.dirname(os.path.abspath(f.filename)) == HERE]
    f = (ours or frames or [None])[-1]
    return f"{type(e).__name__}: {e}"[:200] + (f" ({os.path.basename(f.filename)}:{f.lineno} {f.name})" if f else "")


def trouble(x):
    """What went wrong: None, "query" (the visitor's mistake), "limit", "fault" (a mistake of the program)
    or "odd": the program stumbled over the query. The page sends no such queries, so it is either
    a mistake of the program or a query written by hand."""
    error = x.get("error")
    if isinstance(error, str) and error.startswith(("database:", "internal")):
        return "fault"
    if "fault" in x:
        return "odd"
    if error is None:
        return None
    return "limit" if str(error).startswith("limit:") else "query"


class Journal:
    longest = 4_000                              # bytes of one line; of a longer query only the size is written
    largest = 100_000_000                        # bytes of one month, so that nobody can fill the disk

    def __init__(self, folder):
        self.folder = folder
        self.lock = threading.Lock()
        self.told = None                         # the last trouble reported

    def write(self, kind, q, ms, hits=None, error=None, fault=None):
        """fault: see place(). Never raises: without the log the site must still work."""
        now = datetime.datetime.now(datetime.timezone.utc)
        x = {"time": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "kind": kind, "ms": ms}
        if hits is not None:
            x["hits"] = hits
        if error is not None:
            x["error"] = str(error)[:200]
        if fault is not None:
            x["fault"] = str(fault)[:300]
        try:
            line = self.line(x if q is None else {**x, "q": prune(q)})
            if len(line) > self.longest:
                line = self.line({**x, "size": len(line)})
            with self.lock:
                os.makedirs(self.folder, exist_ok=True)
                with open(os.path.join(self.folder, f"queries-{now:%Y-%m}.jsonl"), "ab") as f:
                    if f.tell() + len(line) > self.largest:
                        raise OSError(f"{f.name}: the file is full")
                    f.write(line)
        except (OSError, ValueError, RecursionError) as e:
            if self.told != str(e):
                self.told = str(e)
                print(f"Журнал не пишется / the log is not written: {e}", file=sys.stderr, flush=True)

    @staticmethod
    def line(x):
        return (json.dumps(x, ensure_ascii=False) + "\n").encode("utf-8", "replace")


def read(folder):
    """The queries in the log, the oldest first; the time is that of this computer's time zone."""
    for path in sorted(glob.glob(os.path.join(glob.escape(folder), "queries-*.jsonl"))):
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    x = json.loads(line)
                    x["time"] = datetime.datetime.strptime(x["time"], "%Y-%m-%dT%H:%M:%S%z").astimezone()
                    x["kind"]
                except (ValueError, TypeError, KeyError):       # a line cut off when the server stopped
                    continue
                yield x


def describe(q):
    """A query in one line: lemma=nu + form=*aš min=1 max=3 | unit=clause"""
    def fields(x, skip=()):
        if not isinstance(x, dict):
            return str(x)
        return " ".join(k if v is True else f"{k}={value(v)}" for k, v in x.items() if k not in skip)

    def value(v):
        if isinstance(v, list) and not any(isinstance(y, (list, dict)) for y in v):
            return ",".join(map(str, v))
        return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    if not isinstance(q, dict):
        return "…"
    terms = q.get("terms")
    text = " + ".join(fields(x) or "—" for x in terms) if isinstance(terms, list) else fields({"terms": terms})
    rest = fields(q, VIEW | {"terms", "by", "term", "size"})
    if "terms" not in q:                         # a text or a dictionary window
        text, rest = fields(q), ""
    # the text comes from strangers: no control characters in the terminal
    return "".join(c if c.isprintable() else "�" for c in text + (" | " + rest if rest else ""))


def seconds(ms):
    return f"{ms / 1000:.1f} s" if isinstance(ms, (int, float)) else "?"


def report(folder, days=30, last=20):
    """Lines of a summary: how many queries, what went wrong, the slowest, the most frequent and the latest."""
    since = datetime.datetime.now().astimezone().date() - datetime.timedelta(days=days - 1)
    kinds, queries, seen, every = collections.Counter(), [], set(), []
    for x in read(folder):
        if x["time"].date() < since:
            continue
        every.append(x)                                  # errors and times: of every answer
        if x["kind"] == "search":
            q = x.get("q")
            if isinstance(q, dict) and q.get("seed"):    # the page gives every new query a number of its own
                key = json.dumps([q["seed"], {k: v for k, v in q.items() if k not in VIEW}], sort_keys=True)
                if key in seen:                          # the next page of the hits, another order…
                    continue
                seen.add(key)
            queries.append(x)
        kinds[x["kind"]] += 1

    def row(x, *middle):
        q = describe(x["q"]) if "q" in x else ""
        return "  ".join([f"{x['time']:%Y-%m-%d %H:%M}", *middle, x["kind"] + (" " + q if q else "")])

    def clean(text):
        return describe({"terms": [text]})

    wrong = collections.Counter(trouble(x) for x in every)
    limits = collections.Counter(str(x["error"]) for x in every if trouble(x) == "limit")
    yield f"С / since {since}"
    yield f"Запросов / queries: {kinds['search']}"
    yield f"Подсчётов частот / frequency lists: {kinds['stats']}, CSV: {kinds['export']}"
    yield f"Открыто текстов / texts opened: {kinds['document']}, словарей / dictionary entries: {kinds['dictionary']}"
    yield (f"Ошибок / errors: сбой программы / fault {wrong['fault']}, возможный сбой / possible fault {wrong['odd']}, "
           f"лимит / limit {wrong['limit']}, в запросе / in the query {wrong['query']}")
    if limits:
        yield "  " + ", ".join(f"{clean(k)} {n}" for k, n in limits.most_common())
    times = sorted(x["ms"] for x in every if isinstance(x.get("ms"), (int, float)))
    if times:
        yield (f"Время ответа / time of an answer: половина до / half within {seconds(times[len(times) // 2])}, "
               f"95 % до / within {seconds(times[min(len(times) - 1, len(times) * 95 // 100)])}, "
               f"самый долгий / the longest {seconds(times[-1])}")
    faults = [x for x in every if trouble(x) in ("fault", "odd")]
    if faults and last:
        yield "\nСбои и возможные сбои: время, что случилось, запрос / faults and possible faults: time, what happened, query"
        for x in reversed(faults[-last:]):
            yield row(x, clean(x.get("fault") or x.get("error")))
    slow = sorted((x for x in every if isinstance(x.get("ms"), (int, float))), key=lambda x: -x["ms"])[:last]
    if slow:
        yield "\nСамые долгие: время, длительность, итог, запрос / slowest: time, duration, outcome, query"
        for x in slow:
            yield row(x, f"{seconds(x['ms']):>7}", f"{clean(x['error']) if 'error' in x else x.get('hits', ''):>7}")
    if not queries:
        return
    by_day = collections.Counter(x["time"].date() for x in queries)
    top = max(by_day.values())
    yield "\nПо дням / by day"
    for day in sorted(by_day):
        yield f"{day} {by_day[day]:6} {'█' * -(-by_day[day] * 40 // top)}"
    yield "\nСамые частые / most frequent"
    for text, n in collections.Counter(describe(x.get("q")) for x in queries).most_common(last):
        yield f"{n:6}  {text}"
    yield "\nПоследние: время, найдено, запрос / latest: time, hits, query"
    for x in reversed(queries[-last:] if last else []):
        found = clean(x["error"]) if "error" in x else x.get("hits", "")
        yield f"{x['time']:%Y-%m-%d %H:%M} {found:>7}  {describe(x.get('q'))}"
