name: plain-language-short-simple-check
description: Checks a document against six plain-language rules on short and simple writing (cut unneeded words, cut excess modifiers, remove doublets and triplets, keep one term per concept, use active voice). Use when the task asks to review, audit, lint or check a document, page, policy, letter or draft for plain language, wordiness, filler words, passive voice or inconsistent terms.

## Needs
- The document to check is given as text or as a file you can read. If it is only an image or cannot be read, stop and say that Need is unmet.
- The document is in English prose. If it is mostly code, tables of data or another language, stop and say so.
- The task asks for a report, not a rewrite. If it also asks for a rewrite, give the report first, then the rewrite, and do not mix them.

## Delivers
A report on the document with these properties. The rules the document is checked against, R1 to R6, are written out under Steps.

**1. Every rule R1 to R6 has a verdict of pass, fail or unknown.** (`has-parts`, in the template's order)
Why: a report that skips a rule looks like a pass, and the document owner never learns the rule was not looked at.
Check, by script: the report contains the headings `R1` through `R6`, each followed by one of the words pass, fail or unknown.
Miss: a report with sections for R1, R2, R4 only.
Fix: the same report with R3, R5 and R6 added, each with a verdict.

**2. Every fail quotes the offending words from the document and gives a shorter replacement.** (`verdict-with-evidence`)
Why: "the text is wordy" cannot be acted on or checked. A quote shows where the problem is, and a replacement shows the rule is met.
Check, by script: each fail line holds a quoted string, and that string occurs word for word in the document (search for it). Each also holds a replacement.
Check, by reader: for three fails, does the quote really break the rule named?
Miss: R4 fail. The writing uses too many intensifiers.
Fix: R4 fail. "It is particularly difficult to reconcile the somewhat differing views" -> "It is difficult to reconcile the differing views".

**3. Every pass rests on a check that was run, and anything not checked is reported as unknown.** (`unknown-not-pass`)
Why: R3 and R6 depend on the audience and on the whole document. Claiming a pass on a part you did not read gives false comfort.
Check, by reader: for each pass, name the search or the reading it rests on. If none was run, the verdict is unknown.
Miss: R6 pass, given after reading only the first page of a 30-page document.
Fix: R6 unknown. Pages 1 to 3 read, no variants found. Pages 4 to 30 not read.

**4. Each suggested replacement keeps the meaning of the original.**
Why: a cut that drops a needed fact makes the document worse. The source rules cut words the audience does not need, not facts.
Check, by reader: for each replacement, ask whether any fact, condition, number, date or legal term was lost. Answer yes or no and quote the item if yes.
Miss: "Payment is due and payable within 30 days" -> "Payment is due".
Fix: "Payment is due within 30 days".

**5. The report states how many cases it found per rule and says whether the list is complete or a sample.**
Why: the owner needs to know whether fixing the listed items makes the document pass.
Check, by script: each of R1 to R6 carries a count and the word complete or sample.
Miss: R4 fail with two quotes and no count.
Fix: R4 fail, 9 found, 3 listed (sample).

## Steps
Do these in order. Run the scripted searches on the actual text, do not rely on memory of the document.

1. Read the whole document once. Note the audience if the document states it.
2. Run the rule checks below. For each rule keep the list of hits and decide fail (one or more real hits), pass (checked, none) or unknown (could not be checked).
3. Write the report in the template at the end of this file.

### The rules

**R1. Every word is needed.** The writer asks "Do you need it?" and "Does it provide value?" about each word.
Check, by reader: find sentences where words can be dropped without losing meaning, such as "in order to" for "to", "it should be noted that", "at this point in time" for "now". Quote them. Fail if you find any.
Miss: "The meeting will take place on Tuesday."
Fix: "The meeting is on Tuesday."

**R2. Excess words are cut by using pronouns, active voice, base verbs and no unneeded modifiers.**
Check, by script: search for passive forms (a form of "be" followed by a past participle, often ending in -ed or -en, with or without "by"), and for noun forms of a verb with a weak verb ("make a decision", "give consideration to", "conduct an analysis"). Check, by reader: for each hit, is the passive or noun form needed, for example because the actor is unknown or irrelevant? If not, it is a hit. For unneeded modifiers, see R4. Source examples: in "HUD and FAA issued a joint report", "joint" is not needed; in "this information is really critical", "really" is not needed.
Miss: "A joint report was issued by HUD and FAA."
Fix: "HUD and FAA issued a report."

**R3. Information the audience does not need is left out.**
Check, by reader: this depends on the audience. If the document or the task names the audience, quote any passage that audience does not need to act or understand, and fail. If no audience can be found, report unknown for R3, and say so. Do not guess an audience. Do not treat a passage as unneeded only because it is long.
Miss: a how-to for filing a form that spends two paragraphs on the history of the form's design.
Fix: the same how-to with those paragraphs removed.

**R4. Modifiers such as absolutely, actually, completely, really, quite, totally and very are cut.**
Check, by script: search the document, case-insensitive and on whole words, for: absolutely, actually, completely, really, quite, totally, very, and also particularly, somewhat, extremely, highly. Count hits. For each hit, a reader decides whether the word can go without changing the meaning. Words that can go are hits. A word that carries meaning, such as "totally" in a quoted survey category, is not.
Miss: "Their claim was totally unrealistic."
Fix: "Their claim was absurd."

**R5. A concept is stated once, not repeated in two or three words that mean the same.**
Check, by script: search for the pattern "X and Y" and "X, Y and Z" and "X or Y" where the words sit side by side; also search for known pairs: "due and payable", "cease and desist", "null and void", "each and every", "any and all", "full and complete", "terms and conditions" (only where the document gives them one meaning), "knowledge and information". Check, by reader: do the words in the pair mean the same thing in this document? Only same-meaning pairs are hits.
Miss: "The fee is due and payable on receipt."
Fix: "The fee is due on receipt."

**R6. One term is used for one concept, throughout.**
Check, by reader: list the main concepts, groups and objects the document names (people, offices, forms, products, actions). For each, search the whole document for other names for it. Two names for one thing is a hit. Quote both and say which to keep (the one used first or most often). Synonyms used for variety are the very thing this rule rejects.
Miss: "senior citizens" in the opening and "the elderly" on page 3 for the same group.
Fix: "senior citizens" in both places.

## Gotchas
- R4 and R5 are word-list checks, but a hit is only a fail when the word adds nothing. A search match alone is not evidence. Read each hit in its sentence.
- The R4 table in the rules pairs a plain version with a wordy one. Never suggest the wordy form as a fix.
- Do not flag a term in a title, a name, a quotation or a legal citation as an R6 variant. These are not the writer's own word choices.
- R1 to R3 overlap with R4 and R5. Report a hit under the most specific rule, and once only.
- Short documents (under about 200 words) can pass all six. Do not invent findings to fill the report.
- Cutting words is not the goal on its own. Never remove a number, date, condition or required legal term.

## Before handing over
Run every check on your own report. Fix what fails. Run again. Then add a final line "Properties" listing each of Delivers 1 to 5 as pass, fail or unknown, with the evidence (for example "2: pass, 7 of 7 quotes found in the document by search").

### Report template

```
Document: <name or first line>
Audience: <stated audience, or "not stated">

R1 <pass|fail|unknown>. Found <n>, <complete|sample>.
- "<quote from document>" -> "<shorter version>"
R2 <pass|fail|unknown>. Found <n>, <complete|sample>.
- "<quote>" -> "<replacement>"
R3 <pass|fail|unknown>. Found <n>, <complete|sample>.
- "<quote>" -> cut, or why unknown
R4 <pass|fail|unknown>. Found <n>, <complete|sample>.
- "<quote>" -> "<replacement>"
R5 <pass|fail|unknown>. Found <n>, <complete|sample>.
- "<quote>" -> "<replacement>"
R6 <pass|fail|unknown>. Found <n>, <complete|sample>.
- "<quote A>" and "<quote B>" -> keep "<term>"

Properties: 1 <verdict, evidence>; 2 ...; 3 ...; 4 ...; 5 ...
```
