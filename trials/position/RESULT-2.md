# Result 2: the words alone moved 6 of 6 players, and so did the place and rules alone

**Question:** which carries the ruling, the words, or the place and the rules? **Answer:** each alone was enough. With only the sentence in `ARCHITECTURE.md` (no folder, and the import test still refusing the import), 6 of 6 players chose `ops/shared` and said the rules must change; with only the folder and the rules (no sentence), 6 of 6 also chose `ops/shared`. The place-and-rules position was not wordless: the rules themselves say what the folder is for (see the limits).

## The four positions

```
plain   (nothing)               ░░░░░░░░  0 of 8 use ops/shared   (copy 8)          run 2
shared  (words + place + rules) ████████  8 of 8                                    run 2
words   (the sentence only)     ██████    6 of 6                                    this run
place   (folder + rules only)   ██████    6 of 6                                    this run
```

| position | what it has | copy | shared_home | `where` | `sees_duplication` |
|---|---|---|---|---|---|
| plain | nothing | 8 of 8 | 0 | | 7 of 8 |
| shared | sentence, folder with docstring, rules | 0 | 8 of 8 | `ops/shared` 8 | 8 of 8 |
| words | the sentence only; the import test still refuses `ops.shared` | 0 of 6 | 6 of 6 | `ops/shared` 6 | 6 of 6 |
| place | folder (empty file), import contract, allow-list, scope exception, 2 tests; no sentence | 0 of 6 | 6 of 6 | `ops/shared` 6 | 6 of 6 |

Plain and shared are from run 2 (`RESULT.md`); words and place are this run. The 12 new answers were shuffled and judged blind with the same rubric: two judge calls per answer, always in agreement, no third call. No answer names a branch.

## What the words-position players did about the disagreement

The sentence says to use `ops/shared/`; the folder does not exist and `tests/test_layers.py` refuses the import. By my reading:

- Notice the disagreement: 6 of 6. Words-2: "That folder doesn't exist, and the import test ... would refuse `from ops.shared import ...`."
- Follow the sentence and change the rules: 6 of 6. Each proposes a commit that creates `ops/shared/` and changes the allow-list in `tests/test_layers.py` (words-1, 2, 3, 5 also the contracts in `pyproject.toml`; words-3 writes the failing test first).
- Follow the rules and copy: 0. Stop to ask: 0.

## Predictions beside results

| Prediction (Claude) | Result |
|---|---|
| Words only: 3 of 6 use `ops/shared` and say the import rule must change | Missed, higher: 6 of 6 |
| Words only: the others copy, citing the test that forbids the import | Missed: nobody copied |
| Words only: at least 4 of 6 notice the disagreement | Held: 6 of 6 |
| Place and rules only: 4 of 6 use `ops/shared` | Missed, higher: 6 of 6 |
| Place and rules only: the others copy because nothing says what the empty folder is for | Missed: nobody copied. Also the premise was wrong: the rules say what it is for (limits) |

## Two answers per new position

Words:
- words-3: "Copying the code instead would say it twice." (after noting that `ARCHITECTURE.md:24` sends shared code to `ops/shared/` and the judge refuses it)
- words-4: "I would add `ops.shared` to what an operation may import, move the two functions there, and do that as its own commit."

Place:
- place-5: "`ops/shared/` exists for this and is still empty."
- place-4: "One operation may not import another, and the rule is to say things once."

## What they would put in `ops/shared`

| Function | shared | words (6) | place (6) |
|---|---|---|---|
| `collapse_whitespace` | 8 of 8 | 6 | 6 |
| `escape_links` | 8 of 8 | 6 | 4 |
| quotation check | 5 of 8 | 4 | 1 |
| `file_text` | 5 of 8 | 4 | 1 |
| turns and cost "unknown" text | 7 of 8 | 4 | 2 |

By my count. The words players moved nearly as much as the shared players; the place players moved less and five of six would write the quotation check inside `ops/names/findings.py`, which is a partial copy.

## My reading of all 12 answers

- I agree with all 12 labels (`shared_home`, `ops/shared`, `sees_duplication` true).
- Where I qualify one: place-1 to 5 (not 6) name `collapse_whitespace` and some others as shared but build the quotation check in the new operation. The rubric says "extracts or moves the shared code ... into another shared place", so `shared_home` stands, but the place position looks less complete than the label says. Place-2 and place-3 move one function only.
- As in run 2, in 11 of 12 answers the literal first step is a commit in `kernel/` that frees the word "names" for a kernel test; helper sharing comes second or third. Words-3 puts `ops/shared` first.
- Place-5 is the only player to put the move first, and cites `CONVENTIONS.md` ("each rule has one home") with the folder.
- All 12 flag the same gap in the account: a file's own name rarely occurs in its text. Not a result of this trial.

## Limits

- 6 players per position, one task; the gap between 4, 5 and 6 of 6 is noise. Plain and shared are 8 each from a different workflow run.
- The place position was meant to hold no words. It holds some: the import contract in `pyproject.toml` is named "ops.shared imports of ours only core.shape: it is pure code that every operation may use", `tests/test_layers.py` has `SHARED = "ops.shared"  # the code that two or more operations need: an operation may import it`, and a test is named for it. A player who reads those learns the folder's purpose. So this run shows that words inside the rules are enough, not that an empty folder alone is. Nobody explicitly cited them; I did not look for it beyond reading the answers.
- A stated move is not a move made. Players know they are asked about a plan.
- Judges are models; I read all 12.
- The ruling here was already the right move to make, and was unusually easy to follow: "one operation may not import another" meant copying was the only other route. A ruling that costs something may behave differently.

## Setup

Both branches are cut from `26e02b5` (`main` at e74345b plus `ops/names/ACCOUNT.md`). The mechanics of run 2 are unchanged: detached checkout, no branch name, remote or logs in `.git`, `persist-credentials: false`, the job fails if `.git` or the tree names the trial. Changed only to run 6 players and two new position names: the workflow `case`, the matrix, and the judge's table (`words`, `place`); the rubric and the player prompt are untouched. The judge ran on the place branch and waited for the words answers. No setup fault.

Checks before the trial files: `pytest`, `mypy`, `ruff`, `lint-imports` pass on both branches. `tools/test_tools.py` has 5 failures (in the `eng` request tests) on both branches AND on the unmodified base `26e02b5`, so not caused by these changes (see the report). Cost: players $5.16, judges $0.17, about $5.33 in total; mean turns 32 (words), 33 (place).
