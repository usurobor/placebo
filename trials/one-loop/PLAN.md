# One loop: can audit, change and trial run through the same step?

Written 18 Dec 2026, 6:27 PM ET, before anything is built. Follows the [audit log bug](https://github.com/usurobor/placebo/commit/ff81d30): a script read property names out of a model's free text, the next audit wrote them differently, and every finding was logged under the wrong label with no error.

## The hypothesis

The repository's three operations can be built on one step with a few constraints. That build adds little code, and it prevents problems already seen in all three.

## The step

0. **Input.** A script assembles it from files: a fixed instruction, the files the operation names, the schema with one valid example, and `TRAIL.md` for any operation that writes. The input is stored with the output.
1. **Call.** The model returns JSON only.
2. **Validate.** `cue vet` against the operation's schema. On failure, one retry that shows the model the error. Then the run fails.
3. **Verify.** A script checks each receipt by running something. A receipt that fails is counted and kept out of what gets rendered.
4. **Render.** Scripts write the documents and the commit message from the stored records. No model is involved.
5. **Commit.** The records, the rendered files, and one `Trail:` line per finding where there are findings.

## The three operations

| | Audit | Change | Trial (one solve) |
|---|---|---|---|
| Model returns | Findings: file, property, sentence, quote | Edits: file, old text, new text, reason, properties | An answer in a fixed envelope |
| Receipt check | The quote is in the file; the property is in the trail | The edit applies; the tests pass; each number in new text appears in a file that the same edit links | The scorer runs on the answer |
| Rendered | `AUDIT.md`, the log lines | The changed files, the commit message | `RESULTS.md` |

Layout: `tools/step.py` is the one loop. Each operation is `ops/<name>/` with four files: `instruction.md`, `schema.cue`, `verify.py`, `render.py`. A trial maps the step over tasks, arms and repeats and then renders one report.

## Order

Audit, then change, then trial. Each is built, run once for real, and committed before the next starts.

## Measures

1. **Same pattern.** Does `tools/step.py` name any operation? Does any operation need a file beyond its four?
2. **Size.** Lines in `tools/*.py` plus `ops/**`, against 589 lines in `tools/*.py` before. New dependencies. Lines of code inside workflow files.
3. **Problems prevented.** Replays of real failures, kept as tests: each must be rejected with an error.
4. **The solver's envelope.** Two arms of [prime](../prime/REPORT.md), `none` and `prime-judgment`, 20 fresh copies each, answering as JSON through the step. Compared with 5.00 and 2.45 in the original run.

## What this does not test

Whether the loop prevents failures of judgment: a claim made without rereading the source, a fact left out, a claim beyond the evidence, text a reader cannot follow. Those stay with the audit.
