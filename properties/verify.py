#!/usr/bin/env python3
"""Resolve instances of library properties. No model involved.

  verify.py FILE [FILE ...]   (YAML or JSON)

Each file holds one instance or a list of instances (see library.cue).
For evidence, the script finds the exact text at the locator and prints it; a reader then
judges whether that text supports the claim. For git-repo checks the script gives the verdict.
Exit code 1 if any evidence does not resolve or any check could not run. A check that fails is a result, not an error.
"""
import yaml
import datetime, hashlib, json, os, pathlib, subprocess, sys, tempfile, urllib.request

CACHE = pathlib.Path(os.environ.get("EVIDENCE_CACHE", tempfile.gettempdir())) / "evidence-cache"
FILES = [pathlib.Path(p) for p in os.environ.get("EVIDENCE_FILES", "").split(":") if p]

def git(*a, cwd=None):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, timeout=120)

def checkout(repo, rev):
    d = CACHE / hashlib.sha256(repo.encode()).hexdigest()[:16]
    if not d.exists():
        d.mkdir(parents=True); git("init", "-q", cwd=d)
    if git("cat-file", "-e", rev + "^{commit}", cwd=d).returncode:
        r = git("fetch", "-q", "--depth", "1", repo, rev, cwd=d)
        if r.returncode:
            return None, r.stderr.strip().splitlines()[-1:] or ["fetch failed"]
        if rev == "HEAD":
            git("update-ref", "refs/evidence/head", "FETCH_HEAD", cwd=d)
    return d, None

def code(at):
    d, err = checkout(at["repo"], at["commit"])
    if err:
        return False, f"cannot fetch commit: {err[0]}"
    r = git("show", f"{at['commit']}:{at['path']}", cwd=d)
    if r.returncode:
        return False, f"no file {at['path']} at {at['commit'][:7]}"
    text = r.stdout.splitlines()
    b, e = at["lines"]["begin"], at["lines"]["end"]
    if e > len(text):
        return False, f"{at['path']} has {len(text)} lines; asked for {b}-{e}"
    return True, "\n".join(f"{n:>5}  {text[n - 1]}" for n in range(b, e + 1))

def find_file(at):
    for root in FILES + [CACHE]:
        for p in root.glob("*") if root.exists() else []:
            if p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest() == at["sha256"]:
                return p
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / (at["sha256"][:16] + ".pdf")
    try:
        req = urllib.request.Request(at["url"], headers={"User-Agent": "placebo-evidence"})
        p.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    except Exception as e:
        return None
    return p if hashlib.sha256(p.read_bytes()).hexdigest() == at["sha256"] else None

def pdf(at):
    p = find_file(at)
    if not p:
        return False, "file with this SHA-256 is not available and the URL does not return it"
    r = subprocess.run(["pdftotext", "-f", str(at["page"]), "-l", str(at["page"]), str(p), "-"],
                       capture_output=True, text=True)
    if r.returncode:
        return False, "pdftotext failed on that page"
    squash = lambda s: " ".join(s.split())
    if squash(at["quote"]) not in squash(r.stdout):
        return False, f"quote not found on page {at['page']}"
    return True, f"page {at['page']}: \"{squash(at['quote'])}\""

def web(at):
    import html.parser
    class Text(html.parser.HTMLParser):
        def __init__(self):
            super().__init__(); self.out = []; self.skip = 0
        def handle_starttag(self, tag, attrs):
            self.skip += tag in ("script", "style")
        def handle_endtag(self, tag):
            self.skip -= tag in ("script", "style") and self.skip > 0
        def handle_data(self, data):
            if not self.skip:
                self.out.append(data)
    squash = lambda x: " ".join(x.split())
    bare = lambda x: "".join(x.split()).lower()      # inline markup splits text mid-sentence, so compare without spaces
    who = ", ".join(x for x in (at.get("title"), at.get("publisher")) if x)
    said = f"\"{squash(at['quote'])}\"" + (f" ({who})" if who else "")
    why = []
    for label, url in (("the page", at["url"]), ("the archived copy", at.get("archive"))):
        if not url:
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "placebo-evidence"})
            for attempt in (1, 2, 3):                      # a site refusing once is not a lost source
                try:
                    raw = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace"); break
                except Exception:
                    if attempt == 3:
                        raise
                    import time; time.sleep(10 * attempt)
        except Exception as e:
            why.append(f"{label} could not be fetched ({type(e).__name__})"); continue
        t = Text(); t.feed(raw)
        if bare(at["quote"]) in bare("".join(t.out)):
            return True, f"found on {label}: {said}"
        why.append(f"{label} no longer holds the quote")
    # the quote survives in the record; what is lost is the means to check it
    return False, f"quote kept, not verifiable today: {'; '.join(why)}. Last seen {at['retrieved']}: {said}"

def run(at):
    r = git("show", f"{at['commit']}:{at['path']}")
    return (True, f"{at['path']} exists at {at['commit'][:7]}") if r.returncode == 0 else (False, "no such path at that commit")

def repo_alive(c):
    d, err = checkout(c["repo"], "HEAD")
    if err:
        return False, f"cannot fetch: {err[0]}"
    when = git("log", "-1", "--format=%cI", "FETCH_HEAD", cwd=d).stdout.strip()
    age = (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(when)).days / 30.44
    ok = age <= c["within_months"]
    return ok, f"latest commit {when[:10]}, {age:.0f} months ago; limit {c['within_months']}"

def repo_licensed(c):
    d, err = checkout(c["repo"], "HEAD")
    if err:
        return False, f"cannot fetch: {err[0]}"
    names = git("ls-tree", "--name-only", "FETCH_HEAD", cwd=d).stdout.split()
    lic = [n for n in names if n.upper().split(".")[0] in ("LICENSE", "LICENCE", "COPYING")]
    if not lic:
        return False, "no licence file at the top level"
    first = git("show", f"FETCH_HEAD:{lic[0]}", cwd=d).stdout.strip().splitlines()[:1]
    return True, f"{lic[0]}: {first[0].strip() if first else ''}"

def resolve(x):
    if "at" in x:
        kind = x["at"]["kind"]
        return {"code": code, "pdf": pdf, "web": web, "run": run}[kind](x["at"])
    return {"git-repo.alive": repo_alive, "git-repo.licensed": repo_licensed}[x["property"]](x)

def main(files):
    bad = 0
    for f in files:
        data = yaml.safe_load(pathlib.Path(f).read_text())      # YAML reads JSON too
        if isinstance(data, dict) and "receipt" in data:     # a case: its article and its receipt
            print(f"== {data['subject']}: {data['verdict']}")
            try:                                              # case.established
                urllib.request.urlopen(urllib.request.Request(data["article"], headers={
                    "User-Agent": "placebo-evidence/1 (https://github.com/usurobor/placebo)"}), timeout=60).read(1)
                print(f"[RESOLVED] case.established: {data['article']}")
            except Exception as e:
                print(f"[UNRESOLVED] case.established: {data['article']} ({type(e).__name__})"); bad += 1
                if os.environ.get("GITHUB_ACTIONS"):
                    print(f"::error title={pathlib.Path(f).name}::article could not be fetched | {data['article']}")
            r = data["receipt"]                               # case.receipted
            data = [{"claim": r["claim"], "at": {"kind": "web", "quote": r["quote"], "title": r["from"],
                                                 "url": r["verify"]["url"], "retrieved": r["verify"]["retrieved"]}}]
        if isinstance(data, dict) and "findings" in data:    # an assessment: leaf findings; composites are derived
            defs = {}
            for d in (pathlib.Path(__file__).resolve().parent / "defs").glob("**/property.yaml"):
                x = yaml.safe_load(d.read_text()); defs[x["name"]] = x
            found = {x["property"]: x for x in data["findings"]}
            for name, x in found.items():
                if name not in defs or "parts" in defs[name]:
                    print(f"[UNRESOLVED] {name}: not a leaf property in properties/defs"); bad += 1
                if x["verdict"] != "unknown" and not x["shows"]:
                    print(f"[UNRESOLVED] {name}: verdict '{x['verdict']}' has no evidence"); bad += 1
            def verdict(name):
                d = defs.get(name, {})
                if "parts" not in d:
                    return found.get(name, {}).get("verdict", "unknown")
                parts = [verdict(n) for n in d["parts"]]          # precedence: fail, then unknown, then pass
                return "fail" if "fail" in parts else "unknown" if "unknown" in parts else "pass"
            def show(name, depth):
                print("  " * depth + f"{name}: {verdict(name)}")
                for n in defs.get(name, {}).get("parts", []):
                    show(n, depth + 1)
            tops = [n for n, d in defs.items() if "parts" in d
                    and not any(n in o.get("parts", []) for o in defs.values())
                    and any(leaf in found for leaf in d["parts"])]
            print(f"== {data['subject']['name']}")
            for n in tops:
                show(n, 1)
            data = [e for x in data["findings"] for e in x["shows"]]
        if isinstance(data, dict) and "before" in data:      # a redesign case
            data = ([{"claim": f"before: {data['before']['label']}", "at": data["before"]["at"]},
                     {"claim": f"after: {data['after']['label']}", "at": data["after"]["at"]}] + data["reasons"])
        for x in data if isinstance(data, list) else [data]:
            ok, detail = resolve(x)
            if "at" in x:      # evidence: resolving is the script's whole job
                tag = "RESOLVED" if ok else "UNRESOLVED" if ok is False else "SKIPPED"
                bad += ok is False
                label = x["claim"]
            else:              # a check: the verdict is the result; only "could not run" is an error
                could_not_run = detail.startswith("cannot fetch")
                tag = "COULD NOT RUN" if could_not_run else "PASS" if ok else "FAIL"
                bad += could_not_run
                label = f"{x['property']} {x['repo']}"
            print(f"[{tag}] {label}")
            print("    " + detail.replace("\n", "\n    "))
            if tag in ("UNRESOLVED", "COULD NOT RUN") and os.environ.get("GITHUB_ACTIONS"):
                where = x.get("at", {}).get("url") or x.get("at", {}).get("path") or x.get("repo", "")
                print(f"::error title={pathlib.Path(f).parent.name}/{pathlib.Path(f).name}::{detail.splitlines()[0]} | {where} | {label[:120]}")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
