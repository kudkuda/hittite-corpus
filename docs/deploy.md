# The search as a public website

The same program can run as a website. It is started with `--site NAME`, works behind [Caddy](https://caddyserver.com/), which gets the HTTPS certificate by itself, and limits what one visitor can ask for. Nothing changes for the search on your own computer.

## What you need

- A Linux server with 2 processors, 4 GB of memory and about 10 GB of free disk space. The architecture may be x86 or ARM.
- A domain or subdomain whose DNS record (A, and AAAA if the server has IPv6) points to the server.
- Ports 80 and 443 open.
- [Docker](https://docs.docker.com/engine/install/) with the compose plugin.

## Start

```
git clone https://github.com/kudkuda/hittite-corpus
cd hittite-corpus/deploy
echo "SITE=hittite.example.org" > .env
docker compose up -d --build
```

Put your own domain instead of `hittite.example.org`, without `https://`. The first build downloads the corpus from Zenodo and the glossary from the Mainz portal and builds the database; this takes a few minutes. Then open the site in the browser.

If the build stops at the download, run the last command again: what has been downloaded stays in the build cache.

## Look after it

| To do | Command, in the folder `deploy` |
|---|---|
| See if it works | `docker compose ps`: the service `search` must be “healthy” |
| Read the messages | `docker compose logs` |
| Update the program | `git pull && docker compose up -d --build`. It takes under a minute; the database is built again (six minutes) only if the files it is built from have changed |
| Update the glossary | `docker builder prune -a`, then `docker compose build --no-cache && docker compose up -d` |
| Stop | `docker compose down` |

The version of the corpus is written in `hittite_corpus/build.py`. When a new one appears on Zenodo, the address, checksum and size there have to be changed, and the program checked with the new data. The site has no data of its own, so there is nothing to back up.

## Limits

They apply only with `--site`.

| Limit | Value | Where |
|---|---|---|
| Hits of one query | 1.2 million for one word, 800,000 for two, 400,000 for five | `Limits.cells` in `search.py` |
| Time of the database for one step of a query | 20 s | `Limits.seconds` |
| Rows of a CSV | 20,000 | `Limits.export` |
| Requests of one visitor | 60 at once, then one per second | `Guard` in `server.py` |
| Queries at the same time | 3; the others wait up to 10 s | `Guard` |
| Memory of the container | 2.5 GB | `deploy/compose.yaml` |

If a query has too many hits, the site says so and shows nothing: a part of the hits would give wrong frequencies. An institution whose users share one address may need a larger `Guard.burst`.

The program must not be reachable past the proxy, because it takes the visitor’s address from the header `X-Forwarded-For`. That is why `compose.yaml` publishes no port for it. If you use another proxy, make sure that it adds the address of the visitor at the end of this header and passes on the header `Host`.

## Privacy

The page says that the site does not store IP addresses or queries and does not use cookies. With these files this is so: neither the program nor Caddy writes a log of requests, and addresses are kept in memory only, for the limits. If you turn on logs or add a visitor counter, change the text (`footPublic` in `web/app.js`). The company that runs the server may have logs of its own, and the law of your country may require a privacy notice or the name of the owner.

## Rights

- Keep the notes on sources and licences at the bottom of the page: CC BY and CC BY-SA require them.
- With `--site` the program does not serve the PDF of Kloekhorst’s dictionary, even if one is connected. The links lead to the Leiden repository.
- The Chicago Hittite Dictionary has a non-commercial licence. The program has only an index of its pages, but do not put advertisements on the site or charge for it without asking.
- The editors of TLHdig [ask](https://zenodo.org/records/24373727) those who develop the data further to consider making the work available through the Hethitologie-Portal Mainz. It is a good idea to write to them before the site opens.
