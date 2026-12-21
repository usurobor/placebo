# First mutation run: 89.6% of the changes to `core/` and `ops/audit/` were noticed by the tests

Run on GitHub, 21 Dec 2026, on `test/mutation-2026-12-21` (run 50832858907). Read-only: nothing was pushed, committed or changed in the real repository.

## The numbers

| | |
|---|---|
| Tool | mutmut 3.10.0 (pytest 9.2.0, Python 3.14 on the GitHub runner) |
| Mutated | every function and method in `core/*.py` and `ops/audit/*.py` (module-level statements are not mutated by mutmut 3) |
| Tests run against each mutant | `tests/core`, `tests/ops`, `tests/integration`, only those that reach the mutated function |
| Mutants | 1359 |
| Killed (a test failed) | 1218 |
| Survived (no test noticed) | 134 |
| Timed out | 7 (each is a loop that never ends: a retry that stopped counting attempts, or a request file left holding text) |
| Not covered (no test reaches the code) | 0 |
| Score | **89.6%** (killed ÷ all). Counting the 7 timeouts as caught: 90.1% |
| Run time | the mutation step took 14 min 25 s (job limit 90 min) |

Never mutated: the tests, `legacy/`, `ops/trial`, `ops/eng`, `tools/`, `trials/`, anything under `runs/`.

## Safety

The job has `contents: read` and `persist-credentials: false`. The tests build their repositories under pytest's temporary folder: `tests/integration/sandbox.py` makes a fresh repository whose remote is `None`, `tests/integration/repos.py` a fresh repository whose remote is a bare repository in the same temporary folder, with `GIT_*` variables removed from every git call. The real `kernel/hooks` run in those copies and make no network calls. No test reaches the network or the real remote, so none was excluded.

## Setup faults on the way (four runs before this one)

1. `also_copy` named a file in a folder mutmut had not made yet.
2. The copy of the code under `mutants/` lacked `legacy/`, which `tests/core/test_llm.py` imports.
3. The copy lacked `tools/`, which the integration tests write into.
4. The integration tests copy the repository's tracked files with `git ls-files` from the root of the copy; inside `mutants/` that lists nothing. `trials/mutation/seed.py` (a pytest plugin for this run only) makes `mutants/` a repository of its own and fills it with the tracked files it lacks.

## How to read the list

"Equivalent" means the change cannot alter what the code does. "A real gap" means no test holds the behaviour named; most are the wording of a message or the line number inside it, which is a weak gap, and a few hold a rule (the strict reading of a model's reply, which rows of TRAIL.md count, a trailer in a commit message). The mutant name is the function and the number mutmut gave it. A line shown as `a/b` is a change that spans lines.

## Survivors by file (134: 120 real gaps, 12 equivalent, 2 unsure)

### `core/_commit.py` (39)

| Line | Mutant | The change | Judgement |
|---|---|---|---|
| 109 | build#16 | `= "Trail"), new=tuple(v for _, k, v in m.trailers if k == "New")` → `= "Trail"), ` | a real gap: no test holds this behaviour: a `New:` trailer is carried into `Commit.new`; the wording and joining of the schema errors a malformed message gives |
| 109 | build#27 | `rs if k == "New` → `rs if k == "XXNewXX` | a real gap: no test holds this behaviour: a `New:` trailer is carried into `Commit.new`; the wording and joining of the schema errors a malformed message gives |
| 109 | build#28 | `rs if k == "N` → `rs if k == "n` | a real gap: no test holds this behaviour: a `New:` trailer is carried into `Commit.new`; the wording and joining of the schema errors a malformed message gives |
| 109 | build#29 | `s if k == "New` → `s if k == "NEW` | a real gap: no test holds this behaviour: a `New:` trailer is carried into `Commit.new`; the wording and joining of the schema errors a malformed message gives |
| 111 | build#31 | `return "; ` → `return "XX; XX` | a real gap: no test holds this behaviour: a `New:` trailer is carried into `Commit.new`; the wording and joining of the schema errors a malformed message gives |
| 111 | build#33 | `'loc'][0]), x['msg']` → `'loc'][0]), None` | a real gap: no test holds this behaviour: a `New:` trailer is carried into `Commit.new`; the wording and joining of the schema errors a malformed message gives |
| 111 | build#35 | `'loc'][0]), x['msg']` → `'loc'][0]), ` | a real gap: no test holds this behaviour: a `New:` trailer is carried into `Commit.new`; the wording and joining of the schema errors a malformed message gives |
| 111 | build#43 | `include_url=Fals` → `include_url=Tru` | a real gap: no test holds this behaviour: a `New:` trailer is carried into `Commit.new`; the wording and joining of the schema errors a malformed message gives |
| 130 | from_text#4 | `n Rejected("\n` → `n Rejected("XX\nXX` | a real gap: no test holds this behaviour: the refusals of a message are joined one to a line |
| 143 | why_not_a_message#2 | `return "; ` → `return "XX; XX` | a real gap: no test holds this behaviour: the refusals of a message are joined with `; ` |
| 149 | to_text#4 | `ValueError("a commit message that breaks the schema: ` → `ValueError("XXa commit message that breaks the schema: XX` | a real gap: no test holds this behaviour: the wording of the error for a message that breaks the schema |
| 62 | read#7 | `hile start >` → `hile start >=` | unsure: `start > 2` to `>= 2`: a message of exactly two lines may not occur in practice |
| 64 | read#16 | ` len(ls) if start == len(ls) or ls[start - 1]` → ` len(ls) if (start == len(ls) or ls[start - 1]) and False` | a real gap: no test holds this behaviour: which paragraph counts as the trailer block, and the line number given to each trailer |
| 64 | read#18 | ` == len(ls) or` → ` == len(ls) and` | a real gap: no test holds this behaviour: which paragraph counts as the trailer block, and the line number given to each trailer |
| 67 | read#42 | `ls[start:], start + 1` → `ls[start:], ` | a real gap: no test holds this behaviour: which paragraph counts as the trailer block, and the line number given to each trailer |
| 67 | read#43 | `rt:], start +` → `rt:], start -` | a real gap: no test holds this behaviour: which paragraph counts as the trailer block, and the line number given to each trailer |
| 67 | read#44 | `:], start + 1` → `:], start + 2` | a real gap: no test holds this behaviour: which paragraph counts as the trailer block, and the line number given to each trailer |
| 71 | skip_marker#7 | `te(m.lines, 1` → `te(m.lines, ` | a real gap: no test holds this behaviour: the line number reported for a skip marker |
| 71 | skip_marker#8 | `te(m.lines, 1` → `te(m.lines, 2` | a real gap: no test holds this behaviour: the line number reported for a skip marker |
| 75 | header_form#2 | `urn None if m.head` → `urn None if (m.head) or True` | a real gap: no test holds this behaviour: the `type(scope): subject` rule on its own refuses a first line of the wrong form, naming that line |
| 75 | header_form#3 | `1: {m.lines[0` → `1: {m.lines[1` | a real gap: no test holds this behaviour: the `type(scope): subject` rule on its own refuses a first line of the wrong form, naming that line |
| 79 | first_line_fits#3 | `lines[0])) >` → `lines[0])) >=` | a real gap: no test holds this behaviour: a first line of exactly 72 characters is accepted (the limit is `at most 72`) |
| 83 | subject_is_one_sentence#1 | `entence" if m.head and re.search(r"[.!?] \S", m.head[2])` → `entence" if (m.head and re.search(r"[.!?] \S", m.head[2])) and False` | a real gap: no test holds this behaviour: a subject of two sentences is refused with its own message |
| 83 | subject_is_one_sentence#10 | `re.search(r"[.!?] \S` → `re.search(r"XX[.!?] \SXX` | a real gap: no test holds this behaviour: a subject of two sentences is refused with its own message |
| 83 | subject_is_one_sentence#3 | `return "line 1: the subject is one sentence` → `return "XXline 1: the subject is one sentenceXX` | a real gap: no test holds this behaviour: a subject of two sentences is refused with its own message |
| 83 | subject_is_one_sentence#4 | `return "line 1: the subject is one sentence` → `return "LINE 1: THE SUBJECT IS ONE SENTENCE` | a real gap: no test holds this behaviour: a subject of two sentences is refused with its own message |
| 87 | subject_is_not_a_banned_word#1 | `changed" if m.head and m.head[2].lower() in _BANNED` → `changed" if (m.head and m.head[2].lower() in _BANNED) and False` | a real gap: no test holds this behaviour: a subject that is a banned word is refused, case-folded, with that message |
| 87 | subject_is_not_a_banned_word#3 | ` 1: {m.head[2` → ` 1: {m.head[3` | a real gap: no test holds this behaviour: a subject that is a banned word is refused, case-folded, with that message |
| 87 | subject_is_not_a_banned_word#5 | `d m.head[2].low` → `d m.head[2].upp` | a real gap: no test holds this behaviour: a subject that is a banned word is refused, case-folded, with that message |
| 91 | second_line_is_blank#1 | `t alone" if len(m.lines) > 1 and m.lines[1]` → `t alone" if (len(m.lines) > 1 and m.lines[1]) and False` | a real gap: no test holds this behaviour: the rule that line 2 must be blank, on a message of two lines, naming line 2 |
| 91 | second_line_is_blank#3 | `2: {m.lines[1` → `2: {m.lines[2` | a real gap: no test holds this behaviour: the rule that line 2 must be blank, on a message of two lines, naming line 2 |
| 91 | second_line_is_blank#6 | `(m.lines) > 1` → `(m.lines) > 2` | a real gap: no test holds this behaviour: the rule that line 2 must be blank, on a message of two lines, naming line 2 |
| 99 | trailer_is_in_the_block#10 | `], 1) if n >` → `], 1) if n >=` | unsure: `n > 2` to `n >= 2`: line 2 must be blank, so another rule may stand in |
| 99 | trailer_is_in_the_block#11 | `, 1) if n > 2` → `, 1) if n > 3` | a real gap: no test holds this behaviour: a `Trail:`/`New:` line outside the trailer block is refused, with its line number |
| 99 | trailer_is_in_the_block#16 | ` re.match(r"(Trail\|New): ` → ` re.match(r"XX(Trail\|New): XX` | a real gap: no test holds this behaviour: a `Trail:`/`New:` line outside the trailer block is refused, with its line number |
| 99 | trailer_is_in_the_block#17 | `re.match(r"(Trail\|N` → `re.match(r"(trail\|n` | a real gap: no test holds this behaviour: a `Trail:`/`New:` line outside the trailer block is refused, with its line number |
| 99 | trailer_is_in_the_block#18 | `e.match(r"(Trail\|New` → `e.match(r"(TRAIL\|NEW` | a real gap: no test holds this behaviour: a `Trail:`/`New:` line outside the trailer block is refused, with its line number |
| 99 | trailer_is_in_the_block#7 | `[:m.start], 1` → `[:m.start], ` | a real gap: no test holds this behaviour: a `Trail:`/`New:` line outside the trailer block is refused, with its line number |
| 99 | trailer_is_in_the_block#8 | `[:m.start], 1` → `[:m.start], 2` | a real gap: no test holds this behaviour: a `Trail:`/`New:` line outside the trailer block is refused, with its line number |

### `core/_execution.py` (27)

| Line | Mutant | The change | Judgement |
|---|---|---|---|
| 124 | current#4 | `ookupError("no execution is current: a run must begin first` → `ookupError("XXno execution is current: a run must begin firstXX` | a real gap: no test holds this behaviour: the wording of the error when no execution is current |
| 159 | _inside#6 | ` ValueError(f"{path!r} is the repository itself, not a file of it"` → ` ValueError(None` | a real gap: no test holds this behaviour: the wording of the error for the repository root itself |
| 161 | _inside#19 | ` ValueError(f"{path!r} is under .git, runs/ or requests/: git, the records and the requests are core's own"` → ` ValueError(None` | a real gap: no test holds this behaviour: the wording of the error for a path under .git, runs/ or requests/ |
| 287 | _the#1 | `is not None and` → `is not None or` | equivalent (the change cannot alter behaviour): an `assert` that only guards the types; `or` and `and` differ only where a run has one without the other, which the code never builds |
| 302 | _sync#13 | `py(update={"written` → `py(update={"XXwrittenXX` | a real gap: no test holds this behaviour: on a failed pull, the reason is written to the record (`written`) as well as shown |
| 302 | _sync#14 | `py(update={"written` → `py(update={"WRITTEN` | a real gap: no test holds this behaviour: on a failed pull, the reason is written to the record (`written`) as well as shown |
| 316 | _what_the_operation_said#9 | `ssert_never(never` → `ssert_never(None` | equivalent (the change cannot alter behaviour): `assert_never` on an unreachable branch |
| 343 | _begin_the_run#58 | `{"ex": ex, "attempt` → `{"ex": ex, "XXattemptXX` | equivalent (the change cannot alter behaviour): `attempt` is 1 by default, so the update sets what is already there |
| 343 | _begin_the_run#59 | `{"ex": ex, "attempt` → `{"ex": ex, "ATTEMPT` | equivalent (the change cannot alter behaviour): `attempt` is 1 by default, so the update sets what is already there |
| 373/381 | _commit_succeeded#16 | `ten": why, "shown` → `ten": why, "XXshownXX` | a real gap: no test holds this behaviour: on a refused commit, the `shown` reason reaches the outcome (the key is never read back) |
| 373/381 | _commit_succeeded#17 | `ten": why, "shown` → `ten": why, "SHOWN` | a real gap: no test holds this behaviour: on a refused commit, the `shown` reason reaches the outcome (the key is never read back) |
| 373/381 | _commit_succeeded#50 | `ten": why, "shown` → `ten": why, "XXshownXX` | a real gap: no test holds this behaviour: on a refused commit, the `shown` reason reaches the outcome (the key is never read back) |
| 373/381 | _commit_succeeded#51 | `ten": why, "shown` → `ten": why, "SHOWN` | a real gap: no test holds this behaviour: on a refused commit, the `shown` reason reaches the outcome (the key is never read back) |
| 398 | _undo_the_change#14 | `left)})" if left` → `left)})" if (left) or True` | a real gap: no test holds this behaviour: the note `and it could not all be undone` appears only when something is left, and the reason is written to the record when a commit is refused |
| 398 | _undo_the_change#17 | ` left else "` → ` left else "XXXX` | a real gap: no test holds this behaviour: the note `and it could not all be undone` appears only when something is left, and the reason is written to the record when a commit is refused |
| 399 | _undo_the_change#18 | `rite_failed(lif` → `rite_failed(Non` | a real gap: no test holds this behaviour: the note `and it could not all be undone` appears only when something is left, and the reason is written to the record when a commit is refused |
| 399 | _undo_the_change#23 | `py(update={"written` → `py(update={"XXwrittenXX` | a real gap: no test holds this behaviour: the note `and it could not all be undone` appears only when something is left, and the reason is written to the record when a commit is refused |
| 399 | _undo_the_change#24 | `py(update={"written` → `py(update={"WRITTEN` | a real gap: no test holds this behaviour: the note `and it could not all be undone` appears only when something is left, and the reason is written to the record when a commit is refused |
| 408 | _put_back_what_the_run_wrote#17 | `rite_failed(lif` → `rite_failed(Non` | equivalent (the change cannot alter behaviour): `_write_failed` does not read its `life` argument, so passing None changes nothing (a dead parameter) |
| 422 | _write_failed#26 | `esult in (("add` → `esult in (("XXaddXX` | a real gap: no test holds this behaviour: the names `add` and `commit` in `git add of the record failed` (the wording that says which step failed) |
| 422 | _write_failed#27 | `esult in (("add` → `esult in (("ADD` | a real gap: no test holds this behaviour: the names `add` and `commit` in `git add of the record failed` (the wording that says which step failed) |
| 422 | _write_failed#33 | `older))), ("commit` → `older))), ("XXcommitXX` | a real gap: no test holds this behaviour: the names `add` and `commit` in `git add of the record failed` (the wording that says which step failed) |
| 422 | _write_failed#34 | `older))), ("commit` → `older))), ("COMMIT` | a real gap: no test holds this behaviour: the names `add` and `commit` in `git add of the record failed` (the wording that says which step failed) |
| 437 | _note_the_record_is_uncommitted#15 | `put back: {'; ` → `put back: {'XX; XX` | a real gap: no test holds this behaviour: the `; ` between the files that could not be put back, in the record's failure entry |
| 446 | _decline#22 | `body=why + ".` → `body=why + "XX.XX` | a real gap: no test holds this behaviour: the body of the commit that removes a request naming no operation |
| 49 | _now#1 | `atetime.now(timezone.utc` → `atetime.now(None` | a real gap: no test holds this behaviour: the time of a run is timezone-aware UTC (the runner's local time is UTC, so a naive time looks the same) |
| 523 | _outcome#19 | `quest else "` → `quest else "XXXX` | a real gap: no test holds this behaviour: the `request_path` of an outcome with no request is the empty string |

### `core/_llm.py` (37)

| Line | Mutant | The change | Judgement |
|---|---|---|---|
| 104 | generate#76 | `um([None if r.turns is Non` → `um([None if (r.turns is None) and Fals` | a real gap: no test holds this behaviour: the totals when the model's command reports no turns; the wording of the reasons for no call and a refused reply |
| 105 | generate#90 | `rns=None if turns is Non` → `rns=None if (turns is None) and Fals` | a real gap: no test holds this behaviour: the totals when the model's command reports no turns; the wording of the reasons for no call and a refused reply |
| 107 | generate#98 | `refused or "the reply was refused` → `refused or "XXthe reply was refusedXX` | a real gap: no test holds this behaviour: the totals when the model's command reports no turns; the wording of the reasons for no call and a refused reply |
| 107 | generate#99 | `refused or "the reply was refused` → `refused or "THE REPLY WAS REFUSED` | a real gap: no test holds this behaviour: the totals when the model's command reports no turns; the wording of the reasons for no call and a refused reply |
| 48 | _failure_of#11 | `'}): {m or 'no message` → `'}): {m or 'XXno messageXX` | a real gap: no test holds this behaviour: the fallback words `no kind` and `no message` when the model's command gives none |
| 48 | _failure_of#12 | `'}): {m or 'no message` → `'}): {m or 'NO MESSAGE` | a real gap: no test holds this behaviour: the fallback words `no kind` and `no message` when the model's command gives none |
| 48 | _failure_of#8 | `ror ({k or 'no kind` → `ror ({k or 'XXno kindXX` | a real gap: no test holds this behaviour: the fallback words `no kind` and `no message` when the model's command gives none |
| 48 | _failure_of#9 | `ror ({k or 'no kind` → `ror ({k or 'NO KIND` | a real gap: no test holds this behaviour: the fallback words `no kind` and `no message` when the model's command gives none |
| 55 | _failure_of#6 | line removed: `case _ as never:      # pragma: no cover  (the type checker proves this unreachable: every` | equivalent (the change cannot alter behaviour): the line removed is the `case _` that the type checker proves unreachable |
| 56 | _failure_of#13 | `ssert_never(never` → `ssert_never(None` | equivalent (the change cannot alter behaviour): `assert_never` on an unreachable branch |
| 62 | explain#3 | `include_url=Fals` → `include_url=Tru` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 65 | explain#14 | `where = ".` → `where = "XX.XX` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 65 | explain#18 | `"loc"]) or "(the whole reply)` → `"loc"]) or "XX(the whole reply)XX` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 65 | explain#19 | `loc"]) or "(the whole reply` → `loc"]) or "(THE WHOLE REPLY` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 66 | explain#20 | `got = "" if x["type"] in ("missing", "extra_forbidden") else f" (got {json.dumps(x['input'], ensure_ascii=False)[:80]})"` → `got = None` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 66 | explain#21 | `got = "" if x["type"] in ("missing", "extra_forbidden")` → `got = "" if (x["type"] in ("missing", "extra_forbidden")) and False` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 66 | explain#22 | `got = "" if x["type"] in ("missing", "extra_forbidden")` → `got = "" if (x["type"] in ("missing", "extra_forbidden")) or True` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 66 | explain#23 | `got = "` → `got = "XXXX` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 66 | explain#26 | `f x["type"] ` → `f x["type"] not ` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 66 | explain#27 | `type"] in ("missing` → `type"] in ("XXmissingXX` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 66 | explain#28 | `type"] in ("missing` → `type"] in ("MISSING` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 66 | explain#29 | `"missing", "extra_forbidden` → `"missing", "XXextra_forbiddenXX` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 66 | explain#30 | `"missing", "extra_forbidden` → `"missing", "EXTRA_FORBIDDEN` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 66 | explain#31 | `{json.dumps(x['input']` → `{json.dumps(None` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 66 | explain#32 | `nsure_ascii=Fals` → `nsure_ascii=Non` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 66 | explain#34 | `x['input'], ensure_ascii=False` → `x['input'], ` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 66 | explain#37 | `nsure_ascii=Fals` → `nsure_ascii=Tru` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 66 | explain#38 | `ii=False)[:80` → `ii=False)[:81` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 68 | explain#43 | `return "the reply does not fit the shape:\n` → `return "XXthe reply does not fit the shape:\nXX` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 68 | explain#44 | `return "the reply does not fit the shape` → `return "THE REPLY DOES NOT FIT THE SHAPE` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 68 | explain#46 | `hape:\n" + "\n` → `hape:\n" + "XX\nXX` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 68 | explain#47 | `oin(lines[:30` → `oin(lines[:31` | a real gap: no test holds this behaviour: what the model is told about a reply that does not fit the shape: the `got` excerpt of a wrong value (80 characters, non-ASCII kept), the first 30 lines, the wording |
| 73 | _read_reply#2 | `ext, strict=Tru` → `ext, strict=Non` | a real gap: no test holds this behaviour: the reply is read strictly: a number in a string, or a string for a number, is refused |
| 73 | _read_reply#4 | `_json(text, strict=True` → `_json(text, ` | a real gap: no test holds this behaviour: the reply is read strictly: a number in a string, or a string for a number, is refused |
| 90 | generate#10 | `reason = "no call was made` → `reason = "XXno call was madeXX` | a real gap: no test holds this behaviour: the totals when the model's command reports no turns; the wording of the reasons for no call and a refused reply |
| 90 | generate#11 | `reason = "no call was made` → `reason = "NO CALL WAS MADE` | a real gap: no test holds this behaviour: the totals when the model's command reports no turns; the wording of the reasons for no call and a refused reply |
| 90 | generate#9 | `reason = "no call was made"` → `reason = None` | a real gap: no test holds this behaviour: the totals when the model's command reports no turns; the wording of the reasons for no call and a refused reply |

### `core/_repo.py` (1)

| Line | Mutant | The change | Judgement |
|---|---|---|---|
| 46 | put_back#20 | `t restore {', ` → `t restore {'XX, XX` | a real gap: no test holds this behaviour: the `, ` between the files git could not restore |

### `core/_trail.py` (11)

| Line | Mutant | The change | Judgement |
|---|---|---|---|
| 8 | properties#3 | ` line.split("\|"` → ` line.split(None` | a real gap: no test holds this behaviour: which rows of the TRAIL.md table name a property: the header row `Property` and the separator row `---` are left out, and a row with fewer cells is skipped |
| 9 | properties#10 | `2 and cells[1` → `2 and cells[2` | a real gap: no test holds this behaviour: which rows of the TRAIL.md table name a property: the header row `Property` and the separator row `---` are left out, and a row with fewer cells is skipped |
| 9 | properties#11 | `] and cells[1` → `] and cells[2` | a real gap: no test holds this behaviour: which rows of the TRAIL.md table name a property: the header row `Property` and the separator row `---` are left out, and a row with fewer cells is skipped |
| 9 | properties#13 | `ells[1] != "Property` → `ells[1] != "XXPropertyXX` | a real gap: no test holds this behaviour: which rows of the TRAIL.md table name a property: the header row `Property` and the separator row `---` are left out, and a row with fewer cells is skipped |
| 9 | properties#14 | `ells[1] != "P` → `ells[1] != "p` | a real gap: no test holds this behaviour: which rows of the TRAIL.md table name a property: the header row `Property` and the separator row `---` are left out, and a row with fewer cells is skipped |
| 9 | properties#15 | `lls[1] != "Property` → `lls[1] != "PROPERTY` | a real gap: no test holds this behaviour: which rows of the TRAIL.md table name a property: the header row `Property` and the separator row `---` are left out, and a row with fewer cells is skipped |
| 9 | properties#18 | `t set(cells[1` → `t set(cells[2` | a real gap: no test holds this behaviour: which rows of the TRAIL.md table name a property: the header row `Property` and the separator row `---` are left out, and a row with fewer cells is skipped |
| 9 | properties#19 | `(cells[1]) <=` → `(cells[1]) <` | a real gap: no test holds this behaviour: which rows of the TRAIL.md table name a property: the header row `Property` and the separator row `---` are left out, and a row with fewer cells is skipped |
| 9 | properties#21 | `1]) <= set("-` → `1]) <= set("XX-XX` | a real gap: no test holds this behaviour: which rows of the TRAIL.md table name a property: the header row `Property` and the separator row `---` are left out, and a row with fewer cells is skipped |
| 9 | properties#8 | `len(cells) >` → `len(cells) >=` | a real gap: no test holds this behaviour: which rows of the TRAIL.md table name a property: the header row `Property` and the separator row `---` are left out, and a row with fewer cells is skipped |
| 9 | properties#9 | `en(cells) > 2` → `en(cells) > 3` | a real gap: no test holds this behaviour: which rows of the TRAIL.md table name a property: the header row `Property` and the separator row `---` are left out, and a row with fewer cells is skipped |

### `ops/audit/ask.py` (3)

| Line | Mutant | The change | Judgement |
|---|---|---|---|
| 17 | prompt#11 | `.get(TRAIL, ""` → `.get(TRAIL, ` | a real gap: no test holds this behaviour: the prompt when the repository has no TRAIL.md (the default text is never reached) |
| 17 | prompt#12 | `get(TRAIL, "` → `get(TRAIL, "XXXX` | a real gap: no test holds this behaviour: the prompt when the repository has no TRAIL.md (the default text is never reached) |
| 17 | prompt#9 | `.get(TRAIL, ""` → `.get(TRAIL, None` | a real gap: no test holds this behaviour: the prompt when the repository has no TRAIL.md (the default text is never reached) |

### `ops/audit/findings.py` (16)

| Line | Mutant | The change | Judgement |
|---|---|---|---|
| 27 | example#20 | `, sentence="The figure 85% is linked to reports that do not contain it.` → `, sentence="XXThe figure 85% is linked to reports that do not contain it.XX` | a real gap: no test holds this behaviour: the example finding the model is shown (its text, file and quote) |
| 27 | example#21 | `, sentence="T` → `, sentence="t` | a real gap: no test holds this behaviour: the example finding the model is shown (its text, file and quote) |
| 27 | example#22 | ` sentence="The figure 85% is linked to reports that do not contain it` → ` sentence="THE FIGURE 85% IS LINKED TO REPORTS THAT DO NOT CONTAIN IT` | a real gap: no test holds this behaviour: the example finding the model is shown (its text, file and quote) |
| 28 | example#23 | `quote="85% of runs` → `quote="XX85% of runsXX` | a real gap: no test holds this behaviour: the example finding the model is shown (its text, file and quote) |
| 28 | example#24 | `quote="85% of runs` → `quote="85% OF RUNS` | a real gap: no test holds this behaviour: the example finding the model is shown (its text, file and quote) |
| 28 | example#25 | `quote_file="FINDINGS.md` → `quote_file="XXFINDINGS.mdXX` | a real gap: no test holds this behaviour: the example finding the model is shown (its text, file and quote) |
| 28 | example#26 | `quote_file="FINDINGS` → `quote_file="findings` | a real gap: no test holds this behaviour: the example finding the model is shown (its text, file and quote) |
| 28 | example#27 | `e="FINDINGS.md` → `e="FINDINGS.MD` | a real gap: no test holds this behaviour: the example finding the model is shown (its text, file and quote) |
| 48 | reason_refused#4 | `.get(TRAIL, ""` → `.get(TRAIL, None` | a real gap: no test holds this behaviour: the refusal of a finding when the repository has no TRAIL.md (the default text is never reached) |
| 48 | reason_refused#6 | `.get(TRAIL, ""` → `.get(TRAIL, ` | a real gap: no test holds this behaviour: the refusal of a finding when the repository has no TRAIL.md (the default text is never reached) |
| 48 | reason_refused#7 | `get(TRAIL, "` → `get(TRAIL, "XXXX` | a real gap: no test holds this behaviour: the refusal of a finding when the repository has no TRAIL.md (the default text is never reached) |
| 77 | file_text#10 | `or path == "..` → `or path == "XX..XX` | equivalent (the change cannot alter behaviour): the files are a map of repository paths, so `/x` and `../x` are never keys: `get` gives None for them with or without the guard |
| 77 | file_text#3 | `urn None if path.startswith(("/", "../")) or path == ".."` → `urn None if (path.startswith(("/", "../")) or path == "..") and False` | equivalent (the change cannot alter behaviour): the files are a map of repository paths, so `/x` and `../x` are never keys: `get` gives None for them with or without the guard |
| 77 | file_text#5 | `/", "../")) or` → `/", "../")) and` | equivalent (the change cannot alter behaviour): the files are a map of repository paths, so `/x` and `../x` are never keys: `get` gives None for them with or without the guard |
| 77 | file_text#7 | `tartswith(("/` → `tartswith(("XX/XX` | equivalent (the change cannot alter behaviour): the files are a map of repository paths, so `/x` and `../x` are never keys: `get` gives None for them with or without the guard |
| 77 | file_text#8 | `with(("/", "../` → `with(("/", "XX../XX` | equivalent (the change cannot alter behaviour): the files are a map of repository paths, so `/x` and `../x` are never keys: `get` gives None for them with or without the guard |

## Timed out (7, counted apart)

- `core/_execution.py:361` `_try_again`, four mutants (`update=None`, the key `attempt` misspelled twice, `attempt - 1`): the retry count never rises, so the run loops. Caught in effect, by the clock.
- `core/_execution.py:319` `_what_the_operation_said`: the attempt number is not passed. Same loop.
- `core/_execution.py` `_commit_succeeded` and `_decline`: the request file is written as `XXXX` instead of empty, so the request is seen again. Same loop.
