name: check-short-simple-writing
description: Checks a document against six plain-language rules on short, simple writing (cut unnecessary words, excess modifiers, doublets and triplets, and inconsistent terms) and reports each violation with a quote, a line number and a shorter rewrite. Use when the task asks to review, audit, lint or check a document for plain language, wordiness, filler words, "very/really" modifiers, "cease and desist" style pairs, or consistent terminology.

## Needs

- A document in English prose, available as text you can read (plain text, Markdown, or something you can convert to text with a tool you have). If it is not readable or is not English prose, stop and say which need failed.
- The document is the thing under check. You are not asked to rewrite it. If the task asks you to edit it, report findings first and edit only a copy.

## The rules

These are the whole rule set. Do not check anything else and do not invent rules (no passive-voice quota, no sentence-length limit, no reading-grade score).

- **R1. Every word earns its place.** Ask of each word: "Do you need it?" "Does it provide value?"
- **R2. Cut excess with pronouns, active voice, base verbs and no unnecessary modifiers.** Example: in "HUD and FAA issued a joint report," "joint" is not needed. In "this information is really critical," "really" is not needed.
- **R3. Omit information the audience does not need.** Unnecessary words waste the audience's time. Writing should read like a conversation. Subject matter experts should look at the text from the audience's perspective.
- **R4. Cut modifiers such as absolutely, actually, completely, really, quite, totally, very.** They are not necessary and may be nonsensical. Pairs from the source:
  - Say "Their claim was absurd." Not "Their claim was totally unrealistic."
  - Say "It is difficult to reconcile the differing views expressed by the management team." Not "It is particularly difficult to reconcile the somewhat differing views expressed by the management team."
  - Say "Disclosing all facts is important to creating an accurate picture of the Agency's financial position." Not "Total disclosure of all facts is very important to make sure we draw up a total and completely accurate picture of the Agency's financial position."
- **R5. Remove doublets and triplets: repeated concepts in different words.** Pairs from the source:
  - Say "Due". Not "Due and payable".
  - Say "Stop". Not "Cease and desist".
  - Say "Either knowledge or information". Not "Knowledge and information".
- **R6. Use one term per concept, throughout.** If the document says "senior citizens," it must not later say "the elderly" for the same group. Do not swap in synonyms for variety. A different term makes the reader wonder whether a different thing is meant.

## Delivers

A written check report with these properties.

**P1. The report has the three parts of the template below, in order.** (`has-parts`)
Why: a reader who wants only the verdict, or only the fixes, must find them without reading everything.
Check, by script: the report contains the headings `## Summary`, `## Findings` and `## Rule results`, in that order, e.g. `grep -n '^## ' report.md`.
Miss: a report that is a paragraph of prose with no headings.
Fix: the template under "Report template".

**P2. Every finding names a rule, quotes the document's own words, and gives a line number.** (`verdict-with-evidence`, `located-claim`)
Why: a finding with no quote and no place costs the author a search, so nobody acts on it.
Check, by script: every line under Findings matches `^- R[1-6] \| line [0-9]+ \| ".+" \| fix: .+`. Then confirm each quoted string occurs verbatim in the document, e.g. `grep -nF -- "<quote>" doc`.
Check, by reader: open three findings at random. Is the quote on the stated line?
Miss: `- R4 | wordy language in section 2`
Fix: `- R4 | line 41 | "is really critical" | fix: "is critical"`

**P3. Each finding's fix is shorter than the quote and keeps its meaning.** (`within`)
Why: the rules exist to cut words. A fix that is longer, or that drops a fact, defeats them.
Check, by script: word count of the fix text is at most the word count of the quote (the fix may be "(delete)" for a pure cut).
Check, by reader: does the fix say the same thing as the quote, with nothing lost?
Miss: `"has the ability to" | fix: "is able to be"`
Fix: `"has the ability to" | fix: "can"`

**P4. Each finding is a case where the words can go or be replaced without losing meaning.**
Why: flagging a needed word makes the author distrust the whole report. "Joint" in "joint report" was cut in the source example, but "very" in a quotation, a title, a defined term or a legal citation is not the author's own padding.
Check, by reader: for three findings, delete or swap the words as the fix says. Does the sentence still carry the same meaning for the audience? If not, remove the finding.
Miss: R4 on "Very Large Array" (a proper name).
Fix: no finding. Note it under Gotchas-style "skipped" in the summary only if useful.

**P5. All six rules R1 to R6 are reported with a result of pass, fail or unknown, and unknown is used when a check was not run.** (`unknown-not-pass`)
Why: a pass that no check backs up gives false comfort.
Check, by script: `## Rule results` contains exactly six lines, one for each of R1 to R6, each with `pass`, `fail` or `unknown`.
Check, by reader: for each pass, did you run the sweep or read the whole document for it? If not, change it to unknown.
Miss: `R6: pass` after reading only the first page.
Fix: `R6: unknown - read lines 1-120 of 900; terms in the rest not compared`

**P6. A rule reported as fail lists its findings, and a rule reported as pass has none.**
Why: the summary and the findings must agree, or the reader cannot trust either.
Check, by script: for each rule, count findings with that rule id. Fail requires at least one. Pass requires zero.
Miss: `R5: fail` with no R5 line under Findings.
Fix: add the R5 findings, or change the result.

**P7. The document under check is unchanged.** (`free-of`)
Why: a check that edits its subject destroys the author's version and hides what was found.
Check, by script: compare a checksum of the document taken before and after, e.g. `sha256sum doc`.

## Report template

Copy this structure.

```
# Check report: <document name>

## Summary
<One or two sentences: how many findings, which rules failed, whether the whole document was read.>

## Findings
- R4 | line 41 | "is really critical" | fix: "is critical"
- R5 | line 88 | "cease and desist" | fix: "stop"
- R6 | line 130 | "the elderly" | fix: "senior citizens" (term used at line 12)

## Rule results
- R1: fail - 2 findings, e.g. line 57
- R2: pass - read all prose, no unneeded modifiers, no passive padding found
- R3: unknown - no audience stated, could not judge what the audience needs
- R4: fail - 1 finding, line 41
- R5: fail - 1 finding, line 88
- R6: fail - 1 finding, line 130
```

If there are no findings, write `No findings.` under Findings.

## Steps

1. Record a checksum of the document. Read it all. Number its lines (`nl -ba doc` or `cat -n doc`) so line numbers in findings match what the author sees.
2. Run the sweeps below by script. They find candidates only. Judge each hit in context (P4).
3. Read the document yourself for R1, R2, R3 and R6. Scripts cannot decide these.
4. For R6, list the key nouns that name groups, objects, roles or systems. For each, look for a second term used for the same thing. Quote both terms and give the line of the first use in the fix.
5. Write the report from the template. Run the checks under "Before handing over".

Sweep for R4 (case-insensitive, whole words):
`grep -nEiw 'absolutely|actually|completely|really|quite|totally|very|particularly|somewhat|extremely|highly|truly|basically|literally' doc`

Sweep for R5 (case-insensitive; this is a starter list, add pairs you notice while reading):
`grep -nEi 'due and payable|cease and desist|null and void|each and every|any and all|full and complete|terms and conditions|knowledge and information|true and correct|first and foremost|various and sundry|aid and abet|by and large|final and binding' doc`
Then read for other `X and Y` or `X, Y and Z` runs of words that mean the same thing.

## Gotchas

- Only words the rules name or that clearly act the same way (empty intensifiers) belong under R4. Do not flag every adverb, and do not flag "particularly" or "somewhat" unless the sentence reads the same without them. The source itself cuts "particularly" and "somewhat" in its example.
- "Knowledge and information" becomes "Either knowledge or information" in the source: a doublet may be fixed by choosing one word or by turning "and" into "or" when the two concepts really are alternatives. Do not always propose a single word. Not every "X and Y" is a doublet: "rights and responsibilities" names two things. Flag only when the two words say the same thing for this audience.
- R6 is about the same concept getting different names. Do not flag two different things that happen to be similar. Do not ask the author to add synonyms for variety. Repeating the same term is the correct behaviour.
- A word in a quotation, a title, a proper name, a defined term, a code sample or a legal citation is not the author's padding. Skip it (P4).
- R2 and R3 are judgement rules. When the document states no audience, report R3 as unknown rather than pass.
- "Joint" in "joint report" is cut in the source only because the sentence already shows two agencies. Check whether the context supplies the same meaning before cutting a modifier.
- Counting fails and passes: a rule can fail on a single finding. Do not treat a long document with one hit as a pass.
- The rules say nothing about passive voice as a violation on its own. Report passive voice only when it adds words that the active form would cut (R2), and show the shorter active rewrite.

## Before handing over

Run every check above (P1 to P7). Fix what fails. Run them again. Then report each property P1 to P7 as pass, fail or unknown, with the evidence: the command and its result, or the quoted finding you inspected. Put that account after the report, separate from it, so the report itself stays in the template shape.
