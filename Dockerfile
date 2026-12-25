# The search as a website: see docs/deploy.md
FROM python:3.13-slim AS build
WORKDIR /src
COPY hittite.py ./
# Only what the database is built from: the search, the server and the web page are left out,
# so a change to them does not build the database again (six minutes). tests/test_corpus.py checks the list.
COPY hittite_corpus/__init__.py hittite_corpus/build.py hittite_corpus/clitics.py hittite_corpus/corrections.py \
     hittite_corpus/dictionary.py \
     hittite_corpus/editions.py hittite_corpus/genres.py hittite_corpus/morph.py hittite_corpus/parse.py \
     hittite_corpus/signs.py hittite_corpus/writing.py hittite_corpus/*.tsv hittite_corpus/*.jsonl hittite_corpus/
# The corpus and the glossary stay in the build cache and are not downloaded again.
# Without the glossary the search would work, but the site would silently have no links to it.
RUN --mount=type=cache,target=/src/data,sharing=locked \
    python3 hittite.py setup && test -s data/hfr.json && cp data/corpus.sqlite /corpus.sqlite

FROM python:3.13-slim
# fewer memory pools for the threads: otherwise the memory of finished queries is not given back
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 MALLOC_ARENA_MAX=2
WORKDIR /app
# the database first: its layer stays the same when only the program changes
COPY --from=build /corpus.sqlite data/corpus.sqlite
COPY hittite.py LICENSE README.md ./
COPY hittite_corpus hittite_corpus
# the volume with the log of queries gets its owner from here
RUN mkdir /log && chown nobody /log
USER nobody
EXPOSE 8765
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s \
    CMD ["python3", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8765/', timeout=5)"]
ENTRYPOINT ["python3", "hittite.py", "serve", "--bind", "0.0.0.0", "--site"]
CMD ["localhost"]
