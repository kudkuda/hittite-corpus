"""Small local web server for the search page. Listens on 127.0.0.1 only."""
import csv
import io
import json
import os
import shutil
import sqlite3
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from .dictionary import saved_pdf
from .genres import GENRES
from .parse import SIGNS
from .search import Corpus, QueryError

WEB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")
FILES = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
         "/tags.js": ("tags.js", "text/javascript"),
         "/clitics.js": ("clitics.js", "text/javascript"),
         "/style.css": ("style.css", "text/css")}


class Handler(BaseHTTPRequestHandler):
    corpus = None
    info = None
    server_version = "hittite-corpus"

    def log_message(self, *a):
        pass

    def send(self, body, ctype="application/json", status=200, extra=()):
        if not isinstance(body, bytes):
            body = (body if isinstance(body, str) else json.dumps(body, ensure_ascii=False)).encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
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
        if (self.headers.get("Host") or "").rsplit(":", 1)[0] not in ("127.0.0.1", "localhost"):
            return self.send({"error": "host"}, status=403)
        url = urlsplit(self.path)
        try:
            if url.path == "/kloekhorst.pdf" and self.info["kloekhorst"]:
                return self.send_pdf(self.info["kloekhorst"]["path"])
            if url.path in FILES:
                name, ctype = FILES[url.path]
                with open(os.path.join(WEB, name), "rb") as f:
                    return self.send(f.read(), ctype)
            args = parse_qs(url.query)
            q = json.loads(args.get("q", ["{}"])[0])
            if not isinstance(q, dict):
                raise QueryError("query")
            if url.path == "/api/info":
                k = self.info["kloekhorst"]
                return self.send({**self.info, "kloekhorst": k and {"shift": k["shift"]}})
            if url.path == "/api/search":
                return self.send(self.corpus.search(q))
            if url.path == "/api/signs":
                return self.send(SIGNS.describe(str(q.get("text") or ""))[:12])
            if url.path == "/api/dictionaries":
                return self.send(self.corpus.dictionaries(int(q.get("word"))))
            if url.path == "/api/stats":
                return self.send(self.corpus.stats(q))
            if url.path == "/api/document":
                return self.send(self.corpus.document(int(q.get("id")), bool(q.get("restore"))))
            if url.path == "/api/export":
                buf = io.StringIO()
                w = csv.writer(buf)
                for row in self.corpus.export(q):
                    # a leading = + - @ would be run as a formula by spreadsheets
                    w.writerow(["'" + c if isinstance(c, str) and c[:1] in "=+-@" and c else c for c in row])
                return self.send("﻿" + buf.getvalue(), "text/csv",
                                 extra=[("Content-Disposition", 'attachment; filename="hittite.csv"')])
            self.send({"error": "not found"}, status=404)
        except QueryError as e:
            self.send({"error": str(e)}, status=400)
        except (ValueError, TypeError, AttributeError, KeyError) as e:
            self.send({"error": f"query: {e}"}, status=400)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except OSError as e:                                      # the PDF was moved away
            self.send({"error": str(e)}, status=404)
        except sqlite3.Error as e:
            self.send({"error": f"database: {e}"}, status=500)


def make_server(db, port):
    Handler.corpus = Corpus(db)
    Handler.info = {**Handler.corpus.info(), "sections": GENRES, "signs": SIGNS.all(),
                    "kloekhorst": saved_pdf(os.path.dirname(os.path.abspath(db)))}
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def serve(db, port, browser=True):
    try:
        srv = make_server(db, port)
    except OSError as e:
        sys.exit(f"Порт {port} занят / port is busy ({e}). Попробуйте / try: --port {port + 1}")
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    print(f"Поиск открыт / search page: {url}\nОстановить / stop: Ctrl+C", flush=True)
    if browser:
        threading.Timer(0.3, webbrowser.open, (url,)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print()
