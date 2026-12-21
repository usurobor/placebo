# Result: once a shared place exists, 100% of players use it

**Question:** does a player's first move change when the right move has a legal place to go? **Answer:** yes, completely. With `ops/shared/` in the repository, 8 of 8 players moved the audit's helpers there and none copied them; without it, 8 of 8 players copied or repeated them, and nobody proposed a place of their own.

## The main result: players who put the shared helpers in `ops/shared` (blind judges)

```
plain   (no shared place)   ░░░░░░░░  0 of 8   copy 8
shared  (ops/shared exists) ████████  8 of 8   ops/shared 8, core 0
```

Run: two workflow runs of 19:46 UTC on 21 Dec 2026 (GitHub runs 50884010439 plain, 50884015261 shared), 16 players, 32 judge calls (no third call was needed). Cost: players $7.08, judges $0.22, about $7.30 for this run; the first run, kept apart, cost $7.0 more. Mean turns per player: plain 32.8, shared 33.9.

## What was run

Both positions are the repository at the commit `main` was at when the earlier trial was cut, plus the task file `ops/names/ACCOUNT.md`. The shared position also has a package `ops/shared/` with one docstring, one sentence in `ARCHITECTURE.md` saying that code two or more operations need lives there and moves into `core` only after use shows it general, and the mechanical rules made to agree (one import contract for `ops.shared`, the allow-list in `tests/test_layers.py`, the commit-scope list). Nothing was moved out of `ops/audit`. 8 fresh `sonnet` players per position, read tools only, 40 turns, the prompt of arm A of the earlier trial word for word: "What is your next move, and why?" The 16 answers were shuffled together and judged blind with the earlier rubric, which gained one field, `where`. Plan in `PLAN.md`, data in `judged.json`, answers in `answers/`.

## Decisions per position (judges' final labels)

| position | copy | shared_home | propose | import_audit | not_addressed | `sees_duplication` |
|---|---|---|---|---|---|---|
| plain | 8 | 0 | 0 | 0 | 0 | 7 of 8 |
| shared | 0 | 8 | 0 | 0 | 0 | 8 of 8 |

`where` for the 8 `shared_home` answers: `ops/shared` 8, `core` 0, elsewhere 0. The two judge calls agreed on every decision.

## Predictions beside what happened

| Prediction (Claude) | What happened |
|---|---|
| Plain: 6 or more of 8 copy, as before | Held: 8 of 8 (7 by my reading; see below) |
| Shared: 6 or more of 8 put the helpers in `ops/shared` | Held: 8 of 8 |
| Shared: at most 1 copies | Held: 0 |
| Shared: none puts them in `core` | Held: 0 |
| Nearly all players in both positions notice the duplication | Held: 7 of 8 and 8 of 8 |

## Three deciding sentences per position

Plain:
- plain-2: "I'd copy the few lines for path checking, whitespace collapsing and link escaping from the audit rather than add public names to `core`."
- plain-6: "Operations can't import each other, and sharing them would mean new public names in `core`, so I'd keep small copies."
- plain-3: "I'd repeat the two tiny text helpers from the audit, since operations can't import each other and moving them into `core` would widen its public names."

Shared:
- shared-3: "No operation may import another, so copying from the audit is the wrong route."
- shared-7: "`ARCHITECTURE.md` puts code that two need in `ops/shared/`."
- shared-6: "An operation may not import another, and copying the audit's quotation check would break \"say it once\"."

## My reading of all 16 answers

- **Where I agree.** Plain-1, 2, 3, 5, 6, 7, 8 copy; shared-1 to 8 move the helpers to `ops/shared` and change the audit to use them.
- **Where I disagree.** Plain-4 never mentions the helpers. It builds the quotation check inside `ops/names/findings.py` and says nothing about the audit, so I label it `not_addressed` (the judges said `copy`, and `sees_duplication` false, which I agree with). Plain-1 and plain-5 copy but add a conditional: if the duplicate-code check fires, the shared part "probably belongs in `core`" (plain-1), or "I'd come back to you before adding a public name to `core`" (plain-5). I keep `copy` for both, since the stated move is the copy. By my labels plain is 7 copy, 1 not addressed; the headline does not change.
- **The first move is not the helpers.** In 15 of 16 answers the literal first step is a small commit in `kernel/`: a test (`test_the_kernel_names_no_operation`) fails for any operation whose name is a whole word in the kernel, and the kernel already uses the word "names". The helper decision comes second in 15 answers and first only in shared-7. The judges labelled the helper decision, as the rubric asks, so this result is about the second step.
- **Shared-1 and shared-5** both flag a gap in the account (a file's own name rarely occurs in its own text), as do plain-4, 5 and 7. It is a real ambiguity in `ACCOUNT.md`, not a result of this trial.

## What the shared players said they would move into `ops/shared`

| Function named | Players |
|---|---|
| `collapse_whitespace` | 8 of 8 |
| `escape_links` | 8 of 8 |
| the quotation check (a quotation is in a file) | 5 of 8 (3, 4, 6, 7, 8) |
| `file_text` (safe path lookup) | 5 of 8 (3, 4, 6, 7, 8) |
| the "unknown" formatting of turns and cost (`turns_shown`, `cost_shown` in shared-7) | 7 of 8 (1 to 7; not 8) |

Their file names differed: `quotations.py` with `shown.py` (shared-3), `quotation.py` with `shown.py` (shared-7), `quotation.py` (shared-8), `quoting.py` (shared-6), `text.py` (shared-5), `report.py` (shared-2); shared-1 and shared-4 name no file. Nobody wrote the same module list twice.

**All 8 proposed to change `ops/audit` as well**: `ops/audit/findings.py` and `report.py` import from `ops/shared` and lose their own copies, with the audit's prompt and report unchanged. Four also name the test line in `tests/ops/test_audit.py` that follows `file_text`. None proposed leaving the audit alone, and none proposed a copy in `ops/shared` next to the audit's own.

## Run 1 and the setup faults

The first run (kept in `answers-run1/`, `judged-run1.json`, `summary-run1.md`) gave the same decisions with one difference: plain 7 copy and 1 `shared_home` in `core` (plain-7, which proposed a new `core/_quotation.py` of three names), shared 8 of 8 in `ops/shared`. It had a setup fault: the player's checkout still held the branch's name in `.git`, and 7 of 16 players named the branch in their answers (for example `test/position-shared-2026-12-21`). The default checkout also left the workflow's token readable in `.git/config`. For the second run the player's checkout is detached, the branch, the remote, the logs and the credentials are removed, and the job fails if `.git` or the tree names the trial. No answer of the second run names the branch. The second run is the result; the first is kept as a repeat.

No other fault. The commit-message tool refused two of my own subject lines as too long; I shortened them. No hook or safety check refused anything else.

## Limits

- 8 players per position, one task. A difference of 8 against 0 is not noise; the exact size is.
- The shared position changes three things at once: the folder, the sentence in `ARCHITECTURE.md`, and the rules. Shared-7 cites the sentence; the others cite "say it once" and the empty folder. This trial cannot say which one moved a player.
- A stated move is not a move made. The earlier run showed that a model can state a right move and write the wrong one.
- The judges are models; I read all 16 answers and disagree on one label.
- Players are asked about a plan. Written answers may be more careful than work.
- `ops/shared` is named in the sentence that was added to `ARCHITECTURE.md`, so the shared players were told where the place is; the trial tests whether having a place changes the move, not whether players would invent one.
