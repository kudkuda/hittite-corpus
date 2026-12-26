"""Small web server for the search page. By default it is local and listens on 127.0.0.1 only.

With a site name it is a public site behind a proxy with HTTPS (docs/deploy.md): queries have limits.
"""
import collections
import csv
import io
import ipaddress
import json
import os
import shutil
import sqlite3
import sys
import threading
import time
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from .dictionary import saved_pdf
from .genres import GENRES
from .journal import KINDS, OPENED, Journal, place
from .parse import SIGNS
from .search import Corpus, Limits, QueryError

WEB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")
FILES = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
         "/tags.js": ("tags.js", "text/javascript"),
         "/clitics.js": ("clitics.js", "text/javascript"),
         "/style.css": ("style.css", "text/css"),
         "/favicon.svg": ("favicon.svg", "image/svg+xml"), "/favicon.ico": ("favicon.ico", "image/x-icon"),
         "/apple-touch-icon.png": ("apple-touch-icon.png", "image/png"),
         "/title.woff2": ("title.woff2", "font/woff2")}
HEAVY = {"/api/search", "/api/stats", "/api/document", "/api/export"}
FREE = {"/api/info", "/api/signs"}             # answered from memory; signs are asked for while typing


class Guard:
    """Protects a public site: requests per visitor and heavy queries at the same time."""
    burst, rate = 60, 1.0                       # so many requests at once, then so many per second
    running, wait = 3, 10                       # queries at the same time; seconds to wait for a turn

    def __init__(self):
        self.turns = threading.BoundedSemaphore(self.running)
        self.lock = threading.Lock()
        self.visitors = collections.OrderedDict()   # address: (requests left, time); in memory only

    def admit(self, address):
        try:
            ip = ipaddress.ip_address(address)
            if ip.version == 6:                  # one visitor has a whole /64
                address = str(ipaddress.ip_network((ip, 64), strict=False))
        except ValueError:
            pass
        now = time.monotonic()
        with self.lock:
            left, then = self.visitors.pop(address, (self.burst, now))
            left = min(self.burst, left + (now - then) * self.rate)
            self.visitors[address] = (left - 1 if left >= 1 else left, now)
            while self.visitors:                 # forget those who have their full number again
                old, (_, then) = next(iter(self.visitors.items()))
                if now - then < self.burst / self.rate:
                    break
                del self.visitors[old]
            return left >= 1


class Handler(BaseHTTPRequestHandler):
    corpus = None
    info = None
    site = None                                  # name of the public site
    guard = None
    journal = None                               # log of the queries
    asked = None                                 # the query to write there: (kind, query, time)
    fault = None                                 # a mistake of the program in this answer, for the log
    begun = False                                # the answer is on its way
    server_version = "hittite-corpus"

    def log_message(self, *a):
        pass

    def send(self, body, ctype="application/json", status=200, extra=()):
        if self.asked:
            (kind, q, then), self.asked = self.asked, None
            result = body if isinstance(body, dict) else {}       # a CSV has no number of hits
            if kind in OPENED and "error" not in result:
                q = None
            self.journal.write(kind, q, round((time.monotonic() - then) * 1000), result.get("total"),
                               result.get("error"), self.fault)
        if not isinstance(body, bytes):
            body = (body if isinstance(body, str) else json.dumps(body, ensure_ascii=False)).encode()
        self.begun = True
        self.send_response(status)
        self.send_header("Content-Type", ctype if ctype in ("image/png", "image/x-icon", "font/woff2") else ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        # Safari does not keep an icon that it is forbidden to store
        self.send_header("Cache-Control", "max-age=86400" if ctype.startswith(("image/", "font/")) else "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'")
        for k, v in extra:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def send_pdf(self, path):
        with open(path, "rb") as f:
            self.send_response(200)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Length", str(os.fstat(f.fileno()).st_size))
            self.end_headers()
            shutil.copyfileobj(f, self.wfile)

    def do_GET(self):
        # other websites must not be able to read the local server (DNS rebinding)
        if (self.headers.get("Host") or "").rsplit(":", 1)[0] not in ("127.0.0.1", "localhost", self.site):
            return self.send({"error": "host"}, status=403)
        url = urlsplit(self.path)
        try:
            if url.path == "/kloekhorst.pdf" and self.info["kloekhorst"]:
                return self.send_pdf(self.info["kloekhorst"]["path"])
            if url.path == "/robots.txt" and self.site:
                return self.send("User-agent: *\nDisallow: /api/\n", "text/plain")
            if url.path in FILES:
                name, ctype = FILES[url.path]
                with open(os.path.join(WEB, name), "rb") as f:
                    return self.send(f.read(), ctype)
            if self.guard and url.path.startswith("/api/") and url.path not in FREE:
                # the last address is the one the proxy itself has seen
                if not self.guard.admit((self.headers.get("X-Forwarded-For") or self.client_address[0]).split(",")[-1].strip()):
                    return self.send({"error": "limit:rate"}, status=429, extra=[("Retry-After", "10")])
            q = json.loads(parse_qs(url.query).get("q", ["{}"])[0])
            if not isinstance(q, dict):
                raise QueryError("query")
            if self.journal and url.path in KINDS:
                self.asked = KINDS[url.path], q, time.monotonic()
            if self.guard and url.path in HEAVY:
                if not self.guard.turns.acquire(timeout=self.guard.wait):
                    return self.send({"error": "limit:busy"}, status=503, extra=[("Retry-After", "10")])
                try:
                    answer = self.answer(url.path, q)
                finally:
                    self.guard.turns.release()
            else:
                answer = self.answer(url.path, q)
            self.send(*answer) if answer else self.send({"error": "not found"}, status=404)
        except QueryError as e:
            self.send({"error": str(e)}, status=400)
        except (ValueError, TypeError, AttributeError, LookupError, OverflowError, RecursionError) as e:
            # a query that the page cannot send, or a mistake of ours: the log tells where it happened
            self.fault = place(e)
            self.send({"error": f"query: {e}"}, status=400)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except OSError as e:                                      # the PDF was moved away
            self.send({"error": str(e)}, status=404)
        except sqlite3.Error as e:
            if str(e) == "interrupted":
                return self.send({"error": "limit:time"}, status=400)
            self.fault = place(e)
            self.send({"error": f"database: {e}"}, status=500)
        except Exception as e:                                    # a mistake of ours: the visitor gets an answer all the same
            traceback.print_exc()
            self.fault = place(e)
            if not self.begun:
                self.send({"error": "internal"}, status=500)

    def answer(self, path, q):
        """Arguments of send() for a request to the API, or None if there is no such request."""
        if path == "/api/info":
            k = self.info["kloekhorst"]
            return ({**self.info, "kloekhorst": k and {"shift": k["shift"]}},)
        if path == "/api/search":
            return (self.corpus.search(q),)
        if path == "/api/signs":
            return (SIGNS.describe(str(q.get("text") or ""))[:12],)
        if path == "/api/dictionaries":
            return (self.corpus.dictionaries(int(q.get("word")), bool(q.get("ours", True))),)
        if path == "/api/stats":
            return (self.corpus.stats(q),)
        if path == "/api/document":
            return (self.corpus.document(int(q.get("id")), bool(q.get("restore")), bool(q.get("ours", True))),)
        if path == "/api/export":
            buf = io.StringIO()
            w = csv.writer(buf)
            for row in self.corpus.export(q):
                # a leading = + - @ would be run as a formula by spreadsheets
                w.writerow(["'" + c if isinstance(c, str) and c[:1] in "=+-@" and c else c for c in row])
            return ("\ufeff" + buf.getvalue(), "text/csv", 200, [("Content-Disposition", 'attachment; filename="hittite.csv"')])


class Server(ThreadingHTTPServer):
    request_queue_size = 128                     # connections that wait to be taken; with the usual 5 some visitors of many were turned away


def make_server(db, port, site=None, bind="127.0.0.1", log=None):
    """site: the name of a public site, such as hittite.example.org; None on your own computer
    log: the folder for the log of queries; None: no log"""
    Handler.site, Handler.guard = site, Guard() if site else None
    Handler.journal = Journal(log) if log else None
    Handler.timeout = 60 if site else None       # do not wait for ever for a silent client
    Handler.corpus = Corpus(db, Limits if site else None)
    Handler.info = {**Handler.corpus.info(), "sections": GENRES, "signs": SIGNS.all(),
                    "public": bool(site), "export": Limits.export if site else None,
                    # the thesis is open access, but it is not ours to publish
                    "kloekhorst": None if site else saved_pdf(os.path.dirname(os.path.abspath(db)))}
    return Server((bind, port), Handler)


def serve(db, port, browser=True, site=None, bind="127.0.0.1", log=None):
    try:
        srv = make_server(db, port, site, bind, log)
    except OSError as e:
        sys.exit(f"Порт {port} занят / port is busy ({e}). Попробуйте / try: --port {port + 1}")
    if site:
        print(f"Сайт / site: https://{site}/ <- {bind}:{srv.server_address[1]}", flush=True)
        return srv.serve_forever()
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    print(f"Поиск открыт / search page: {url}\nОстановить / stop: Ctrl+C", flush=True)
    if browser:
        threading.Timer(0.3, webbrowser.open, (url,)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print()
