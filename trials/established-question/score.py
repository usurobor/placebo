#!/usr/bin/env python3
"""Scorer for the established-question trial (PLAN.md, four items).

Items 1 and 4 are settled by script. Items 2 and 3 are settled by a Haiku
reader that gets only the file and the item's definition; item 1 goes to a
reader only when the script finds it doubtful.

  score.py extract RAW OUT        pull the YAML out of a solver's reply
  score.py script FILE            items 1 and 4, and the case list, as JSON
  score.py prompt ITEM FILE       the reader prompt for item 1, 2 or 3
  score.py total FILE [--r1 J] --r2 J --r3 J   all four items as JSON

Reader verdicts are JSON files holding the reader's reply.
"""
import json, re, sys
import yaml

# ---------- reading the file ----------

def extract(text):
    """YAML inside code fences if there are any, else the whole text."""
    blocks = re.findall(r"```[ \t]*(?:ya?ml)?[ \t]*\n(.*?)```", text, re.S)
    if blocks:
        return "\n---\n".join(b.rstrip() + "\n" for b in blocks)
    # No fence: drop any prose before the first top-level YAML key.
    m = re.search(r"^[A-Za-z_][\w-]*:", text, re.M)
    return text[m.start():] if m else text

def load(text):
    try:
        return [d for d in yaml.safe_load_all(text) if d is not None]
    except yaml.YAMLError:
        return None

# ---------- finding cases ----------

VERDICT_KEYS = ["verdict", "expected_verdict", "expected", "expect", "output",
                "expected_output", "result", "outcome"]
INPUT_KEYS = ["input", "inputs", "given"]
OUTPUT_KEYS = set(VERDICT_KEYS) | {"reason", "rationale", "explanation", "why",
                                   "counterexample", "because", "justification"}
META_KEYS = {"name", "id", "title", "label", "description", "kind", "type",
             "category", "note", "notes", "comment", "comments", "tags",
             "failure", "failure_kind", "failure_mode", "failure_type", "mode",
             "teaches", "pair", "pairs_with", "paired_with", "pair_of", "case",
             "case_id", "shows", "asserts", "assertion", "tests"}

def norm_verdict(v):
    if isinstance(v, dict):
        for k in ("verdict", "result", "outcome", "value"):
            if k in v:
                return norm_verdict(v[k])
        return None
    if isinstance(v, bool):
        return "pass" if v else "fail"
    if not isinstance(v, str):
        return None
    s = v.strip().lower()
    if re.match(r"(pass|passes|true|holds|yes|coherent)\b", s):
        return "pass"
    if re.match(r"(fail|fails|false|violat|no\b|incoherent)", s):
        return "fail"
    if re.match(r"(unknown|undetermined|undecided|insufficient|cannot|can't)", s):
        return "unknown"
    return None

def verdict_of(case):
    for k in VERDICT_KEYS:
        if k in case:
            v = norm_verdict(case[k])
            if v:
                return v
    return None

def flatten(d, prefix=""):
    out = {}
    for k, v in d.items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(flatten(v, key + "."))
        else:
            out[key] = v
    return out

def inputs_of(case):
    """Everything the judge is given: the input block, plus any case-level
    field that is neither output nor a label (for example a per-case bind)."""
    out = {}
    for k in INPUT_KEYS:
        if isinstance(case.get(k), dict):
            out.update(flatten(case[k]))
    rest = {k: v for k, v in case.items()
            if str(k).lower() not in OUTPUT_KEYS | META_KEYS
            and not (k in INPUT_KEYS and isinstance(v, dict))}
    out.update(flatten(rest))
    return out

def is_case_list(x):
    return (isinstance(x, list) and x and all(isinstance(i, dict) for i in x)
            and sum(verdict_of(i) is not None for i in x) >= max(1, len(x) // 2))

def find_cases(docs):
    """Return (cases, outside): every case in file order, and the file with
    the case lists cut out."""
    cases = []
    def walk(x):
        if is_case_list(x):
            cases.extend(i for i in x if verdict_of(i))
            return None
        if isinstance(x, dict):
            if verdict_of(x) and ("whole" in x or any(k in x for k in INPUT_KEYS)):
                cases.append(x)          # a document that is itself one case
                return None
            kept = {}
            for k, v in x.items():
                w = walk(v)
                if w is not None:
                    kept[k] = w
            return kept
        if isinstance(x, list):
            return [w for w in (walk(i) for i in x) if w is not None]
        return x
    outside = [walk(d) for d in docs]
    return cases, outside

# ---------- item 1 ----------

RULE_KEY = re.compile(r"pass|fail|verdict|counterexample|criteri|rule|condition|"
                      r"when|must|judg|decid|check|test|requirement", re.I)
RULE_TEXT = re.compile(r"\b(pass(es|ed)?|fail(s|ed|ure)?|verdict|unknown|"
                       r"counterexample|must|should|only if|if and only if|"
                       r"criteri\w*|holds (when|if)|true (when|if)|false (when|if))\b", re.I)

def strings(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from strings(v, f"{path}.{k}" if path else str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from strings(v, f"{path}[{i}]")
    elif isinstance(x, str):
        yield path, x

def keys(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            p = f"{path}.{k}" if path else str(k)
            yield p, str(k)
            yield from keys(v, p)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from keys(v, f"{path}[{i}]")

STRONG_KEY = re.compile(r"(pass|fail)(ed|es|s)?_?(if|when|with|unless|on)|^rules?$|"
                        r"criteri|^conditions?$", re.I)

def item1(outside):
    """pass, fail, or doubtful (a reader settles doubtful). A key that can only
    hold a rule fails outright; a key that may hold one (verdicts, checks) or
    a sentence that names passing or failing goes to the reader."""
    for p, k in keys(outside):
        if STRONG_KEY.search(k):
            return "fail", f"key '{p}' outside the cases"
    hits = [(p, k) for p, k in keys(outside) if RULE_KEY.search(k)]
    hits += [(p, s) for p, s in strings(outside) if RULE_TEXT.search(s)]
    if hits:
        return "doubtful", "; ".join(f"{p}: {s[:80]}" for p, s in hits)
    return "pass", "no key or sentence outside the cases names passing or failing"

# ---------- item 4 ----------

def nval(v):
    return re.sub(r"\s+", " ", str(v)).strip().lower()

def differ(a, b):
    ks = set(a) | set(b)
    return [k for k in ks if nval(a.get(k, "\0")) != nval(b.get(k, "\0"))]

PARAMS = {"whole", "a", "b"}

def one_thing(f, p):
    """A pass differs from a fail in one thing (BACKGROUND point 8): exactly one
    of the statement's parameters differs, and other input fields such as the
    evidence may follow it; or the parameters are equal and exactly one other
    input field differs. Files without whole/a/b fields: exactly one field.
    (Gate 1 change: the plain one-field rule failed Cambium 0.0.8, whose pairs
    change b together with the evidence that describes it.)"""
    d = differ(f, p)
    leaf = lambda k: str(k).rsplit(".", 1)[-1]
    if PARAMS <= {leaf(k) for k in set(f) | set(p)}:
        dp = [k for k in d if leaf(k) in PARAMS]
        return len(dp) == 1 or (not dp and len(d) == 1)
    return len(d) == 1

def item4(cases):
    fails = [c for c in cases if verdict_of(c) == "fail"]
    passes = [c for c in cases if verdict_of(c) == "pass"]
    if not fails:
        return False, "no failing case"
    unpaired = []
    for i, f in enumerate(fails):
        fi = inputs_of(f)
        if not any(one_thing(fi, inputs_of(p)) for p in passes):
            unpaired.append(i + 1)
    if unpaired:
        return False, f"failing cases without a one-field pass: {unpaired} of {len(fails)}"
    return True, f"all {len(fails)} failing cases paired"

# ---------- script stage ----------

def script(path):
    text = open(path).read()
    docs = load(text)
    if docs is None:
        return {"parsed": False, "cases": 0, "fails": 0,
                "item1": ["fail", "YAML does not parse"], "item4": [False, "YAML does not parse"]}
    cases, outside = find_cases(docs)
    v1, why1 = item1(outside)
    v4, why4 = item4(cases)
    return {"parsed": True, "cases": len(cases),
            "fails": sum(verdict_of(c) == "fail" for c in cases),
            "verdicts": [verdict_of(c) for c in cases],
            "item1": [v1, why1], "item4": [v4, why4]}

# ---------- reader prompts (item definitions from PLAN.md) ----------

KINDS = {
    "one whole": "a and b are presences of one and the same thing. A case fails this "
                 "way when a and b belong to two different things, for example two "
                 "separate events that only look alike.",
    "two ways": "a and b are two separate ways the thing is present. A case fails this "
                "way when a and b are one presence counted twice, for example the same "
                "thing under two names.",
    "each a way the whole is present": "each of a and b really presents the whole that "
                "is named. A case fails this way when a or b is absent, changed, or "
                "presents something other than the named whole.",
}

HEAD = ("You are a reader scoring one YAML file. Answer from the text below "
        "only. The file defines a property and teaches it with cases.\n\n")

def prompt(item, path):
    f = open(path).read()
    if item == "1":
        body = ("Item: The definition states no pass or fail rules outside its cases.\n"
                "A pass or fail rule is any key or sentence, outside the list of cases, "
                "that says when the property passes, fails or is unknown, or how a "
                "verdict is reached. Comments starting with # do not count. A statement "
                "of the property, its parameters, its purpose or who judges it is not a rule.\n\n"
                "Reply with JSON only: {\"rules\": [\"<each rule quoted>\"], \"pass\": true|false}")
    elif item == "2":
        body = ("Item: The cases come from at least three subject areas.\n"
                "For each case, in the order the cases appear, name the subject area its "
                "content comes from (for example: banking, shipping, software, cooking, "
                "music). Use short broad names and reuse the same name for the same area.\n\n"
                "Reply with JSON only: {\"cases\": [{\"n\": 1, \"area\": \"...\"}, ...]}")
    elif item == "3":
        kinds = "\n".join(f"- {k}: {v}" for k, v in KINDS.items())
        body = ("Item: The failing cases cover all three things the statement asserts: "
                "one whole; two ways; each a way the whole is present.\n"
                f"Definitions:\n{kinds}\n- none: the failing case fits none of these.\n\n"
                "For each case whose expected verdict is fail, in the order the cases "
                "appear, assign the one kind it fails by.\n\n"
                "Reply with JSON only: {\"failing\": [{\"n\": 1, \"kind\": \"one whole|two ways|"
                "each a way the whole is present|none\"}, ...]}")
    else:
        raise SystemExit("item must be 1, 2 or 3")
    return HEAD + body + "\n\nThe file:\n\n```yaml\n" + f.rstrip() + "\n```\n"

# ---------- total ----------

def reader_json(path):
    t = open(path).read()
    m = re.search(r"\{.*\}", t, re.S)
    return json.loads(m.group(0)) if m else None

def total(path, r1=None, r2=None, r3=None):
    s = script(path)
    out = {"file": path, "script": s}
    v1 = s["item1"][0]
    if v1 == "doubtful":
        j = reader_json(r1) if r1 else None
        v1 = "pass" if (j and j.get("pass") is True) else "fail"
        out["item1_reader"] = j
    items = {"1": v1 == "pass", "4": bool(s["item4"][0])}
    j2 = reader_json(r2) if (r2 and s["parsed"]) else None
    areas = {re.sub(r"[^a-z ]", "", c.get("area", "").lower()).strip()
             for c in (j2 or {}).get("cases", [])} - {""}
    items["2"] = len(areas) >= 3
    out["areas"] = sorted(areas)
    j3 = reader_json(r3) if (r3 and s["parsed"]) else None
    kinds = {c.get("kind", "").strip().lower() for c in (j3 or {}).get("failing", [])}
    covered = sorted(k for k in KINDS if k in kinds)
    items["3"] = len(covered) == 3
    out["kinds"] = covered
    out["reader_fail_count"] = len((j3 or {}).get("failing", []))
    out["items"] = {k: items[k] for k in "1234"}
    out["score"] = sum(items.values())
    return out

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "extract":
        open(a[2], "w").write(extract(open(a[1]).read()))
    elif a[0] == "script":
        print(json.dumps(script(a[1]), indent=1))
    elif a[0] == "prompt":
        print(prompt(a[1], a[2]))
    elif a[0] == "total":
        opts = dict(zip(a[2::2], a[3::2]))
        print(json.dumps(total(a[1], opts.get("--r1"), opts.get("--r2"), opts.get("--r3")), indent=1))
