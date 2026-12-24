#!/usr/bin/env python3
"""Local search in the Hittite corpus TLHdig.

    python3 hittite.py setup     download the corpus and build the database
    python3 hittite.py serve     open the search page in the browser
    python3 hittite.py kloekhorst FILE.pdf     connect your copy of Kloekhorst's dictionary
"""
import argparse
import os
import sqlite3
import sys

if sys.version_info < (3, 9):
    sys.exit("Нужен Python 3.9 или новее / Python 3.9 or newer is required")

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
DB = os.path.join(DATA, "corpus.sqlite")


def main():
    for stream in (sys.stdout, sys.stderr):      # old Windows consoles
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("setup", help="download the corpus and build the database")
    s.add_argument("--zip", help="use an already downloaded TLHdig archive")
    s.add_argument("--jobs", type=int, help="number of processes (default: all cores)")
    s.add_argument("--drafts", action="store_true", help="apply the draft corrections too, to look at them: not for a public site")
    v = sub.add_parser("serve", help="open the search page")
    v.add_argument("--port", type=int, default=8765)
    v.add_argument("--no-browser", action="store_true")
    v.add_argument("--site", metavar="NAME", help="run as the public site NAME behind a proxy, with limits: see docs/deploy.md")
    v.add_argument("--bind", default="127.0.0.1", metavar="ADDRESS", help="with --site: the address to listen on")
    k = sub.add_parser("kloekhorst", help="connect your copy of Kloekhorst's dictionary (PDF of the thesis)")
    k.add_argument("pdf")
    a = ap.parse_args()
    if a.cmd == "kloekhorst":
        from hittite_corpus.dictionary import register_pdf
        os.makedirs(DATA, exist_ok=True)
        try:
            register_pdf(a.pdf, DATA)
        except (OSError, ValueError) as e:
            sys.exit(f"Не подключено / not connected: {e}")
        return print("Словарь подключён / the dictionary is connected")
    if a.cmd == "setup":
        from hittite_corpus import build, corrections, dictionary, editions
        os.makedirs(DATA, exist_ok=True)
        path = a.zip or os.path.join(DATA, "tlhdig.zip")
        if a.zip:
            if not os.path.exists(path):
                sys.exit(f"Нет файла / no such file: {path}")
            if build.md5sum(path) != build.MD5:
                print(f"Внимание: это не {build.EDITION} / warning: the archive is not {build.EDITION}")
        else:
            build.download(path)
        build.build(path, DB, a.jobs, dictionary.load(os.path.join(DATA, "hfr.json")), editions.read(),
                    corrections.read(drafts=a.drafts))
        print("Теперь / now: python3 hittite.py serve")
    else:
        if not os.path.exists(DB):
            sys.exit("Базы ещё нет. Сначала / no database yet, first run: python3 hittite.py setup")
        from hittite_corpus.build import SCHEMA_VERSION
        from hittite_corpus.server import serve
        with sqlite3.connect(DB) as db:
            if db.execute("SELECT value FROM meta WHERE key='schema'").fetchone() != (SCHEMA_VERSION,):
                sys.exit("База построена старой версией программы. Постройте заново / the database is outdated, "
                         "run again: python3 hittite.py setup")
        serve(DB, a.port, not a.no_browser, a.site, a.bind if a.site else "127.0.0.1")


if __name__ == "__main__":
    main()
