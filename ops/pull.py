#!/usr/bin/env python3
"""Pull new items from the feeds in sources/feeds.tsv into sources/inbox.jsonl. No model involved.

  pull.py            fetch every feed, append items not seen before, print counts per feed
  pull.py pending    print items in the inbox that have no triage verdict yet
  pull.py yield      per feed: items pulled, and how many were taken, watched or skipped

Triage verdicts live in sources/triage.jsonl, one line per item: {"id", "verdict", "reason"}.
"""
import datetime, json, pathlib, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

root = pathlib.Path(__file__).resolve().parent.parent
FEEDS, INBOX, TRIAGE = (root / "sources" / n for n in ("feeds.tsv", "inbox.jsonl", "triage.jsonl"))
UA = {"User-Agent": "placebo-casebook (github.com/usurobor/placebo)"}
PER_FEED = 25

def lines(p):
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()

def arxiv(query):
    q = urllib.parse.urlencode({"search_query": query, "sortBy": "submittedDate",
                                "sortOrder": "descending", "max_results": PER_FEED})
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for e in ET.fromstring(get("https://export.arxiv.org/api/query?" + q)).findall("a:entry", ns):
        aid = e.findtext("a:id", "", ns).rsplit("/abs/", 1)[-1]
        yield {"id": "arXiv:" + aid.split("v")[0], "version": aid,
               "title": " ".join(e.findtext("a:title", "", ns).split()),
               "abstract": " ".join(e.findtext("a:summary", "", ns).split())[:1500],
               "published": e.findtext("a:published", "", ns)[:10],
               "url": "https://arxiv.org/pdf/" + aid}

def s2cites(arxiv_id):
    url = ("https://api.semanticscholar.org/graph/v1/paper/arXiv:%s/citations?limit=%d"
           "&fields=title,abstract,externalIds,publicationDate" % (arxiv_id, PER_FEED))
    for row in json.loads(get(url)).get("data", []):
        p = row.get("citingPaper") or {}
        aid = (p.get("externalIds") or {}).get("ArXiv")
        if not aid or not p.get("title"):
            continue
        yield {"id": "arXiv:" + aid, "version": aid, "title": " ".join(p["title"].split()),
               "abstract": " ".join((p.get("abstract") or "").split())[:1500],
               "published": p.get("publicationDate") or "", "url": "https://arxiv.org/pdf/" + aid}

def feeds():
    for l in FEEDS.read_text().splitlines():
        if l.strip() and not l.startswith("#"):
            yield l.split("\t", 2)

def pull():
    seen = {i["id"] for i in lines(INBOX)}
    seen_before = bool(seen)
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    failed = 0
    with INBOX.open("a") as out:
        for name, kind, query in feeds():
            try:
                items = list({"arxiv": arxiv, "s2cites": s2cites}[kind](query))
            except Exception as e:                      # one dead feed must not stop the others
                print(f"{name}: FAILED {type(e).__name__}: {e}"); failed += 1
                time.sleep(3); continue
            new = [i for i in items if i["id"] not in seen]
            for i in new:
                seen.add(i["id"])
                out.write(json.dumps({**i, "feed": name, "pulled": today}) + "\n")
            print(f"{name}: {len(items)} returned, {len(new)} new")
            if len(items) == PER_FEED and len(new) == PER_FEED and seen_before:
                print(f"{name}: SATURATED - every returned item was new, so older new items may have been missed")
            time.sleep(3)                               # arXiv asks for 3 seconds between calls
    return 1 if failed == sum(1 for _ in feeds()) else 0

def main(argv):
    cmd = argv[1] if len(argv) > 1 else "pull"
    if cmd == "pull":
        return pull()
    triage = {t["id"]: t for t in lines(TRIAGE)}
    if cmd == "pending":
        todo = [i for i in lines(INBOX) if i["id"] not in triage]
        for i in todo:
            print(json.dumps({k: i[k] for k in ("id", "published", "feed", "title", "abstract", "url")}))
        print(f"{len(todo)} pending", file=sys.stderr)
        return 0
    if cmd == "yield":
        stats = {}
        for i in lines(INBOX):
            s = stats.setdefault(i["feed"], {"pulled": 0, "take": 0, "watch": 0, "skip": 0})
            s["pulled"] += 1
            v = triage.get(i["id"], {}).get("verdict")
            if v in s:
                s[v] += 1
        for name, s in stats.items():
            print(f"{name}: {s['pulled']} pulled; {s['take']} take, {s['watch']} watch, {s['skip']} skip")
        return 0
    print(__doc__); return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv))
