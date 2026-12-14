name: check-number-style
description: Checks a document's prose against the ONS rules for writing numbers (numerals versus words, ranges, rankings, fractions, millions and billions, Roman numerals, thousands separators, decimals, sentence starts) and reports each rule as pass, fail or unknown with quoted evidence. Use when asked to review, proofread, audit or lint a document for number style, number formatting, or the ONS content style guide on numbers.

## Needs
- The document is available as text you can read in full (Markdown, plain text, HTML or similar), written in English.
- You are asked to check, not to rewrite. Report findings; change the document only if the task also says to.
- If the document cannot be read in full, stop and say so.

Source of the rules: Office for National Statistics service manual, "Writing numbers" (https://service-manual.ons.gov.uk/content/numbers/writing-numbers), Open Government Licence v3.0. Rule numbers R1 to R19 below are the source's.

Out of scope, report as unknown and do not judge: plus and minus signs, page numbers, superscript, telephone numbers, and any rule about numbers not listed here.

## Delivers
A report with one verdict per property below (P1 to P19), plus the two reporting properties (P20, P21). Each of P1 to P19 is a property of the document: it holds when the document has no violation of that rule.

Property format: Statement, Why, Check, Miss and fix. "Script" checks: run a search (grep or a short script) over the prose, then judge each hit by reader, since context decides. Skip code blocks, URLs, file names, reference codes, and quoted titles of things outside the document unless a rule says otherwise.

**P1 (R1). Numbers 10 and over, up to 999,999, are numerals.**
Why: mixed styles for the same kind of number look careless and slow scanning.
Check, by script: search for number words ten, eleven ... ninety, hundred, "twenty-five" and similar. Each hit that is a specific quantity under a million fails. Generalised uses fall under P4, not here.
Miss: Twelve respondents left.
Fix: 12 respondents left.

**P2 (R2). Numbers zero to nine are words, unless technical or precise.**
Why: single digits in running prose are easy to miss; but dates, figure and table titles and statistics need the exact numeral.
Check, by script: search for standalone digits 0 to 9. Pass a hit if it is a date, a figure or table title or label, or a number that relates directly to the statistics being presented (a value, count or percentage reported as data). Otherwise it fails.
Miss: We interviewed 3 managers about the policy.
Fix: We interviewed three managers about the policy.
(Pass: "7 March 2017", "Figure 1", "On the one hand", "the most effective of the two measures".)

**P3 (R3). A range that crosses the 10 boundary uses numerals throughout.**
Why: "nine to 12" mixes styles inside one phrase.
Check, by script: find ranges ("X to Y") where one end is under 10 and the other is 10 or more; both ends must be numerals.
Miss: nine to 12 respondents
Fix: 9 to 12 respondents

**P4 (R4). Generalised numbers are words.**
Why: a vague amount written as a numeral implies precision that is not there.
Check, by reader: find vague quantities (hundreds of, thousands of, "per thousand"). Are they words?
Miss: 100s of years; in their 1,000s; per 1,000 women
Fix: hundreds of years; in their thousands; per thousand women

**P5 (R5). Rankings are words from first to ninth, then numerals with plain (not superscript) endings.**
Why: it is the ranking form of P1 and P2, and superscript endings render badly.
Check, by script: search for ordinals, "1st" to "9th", and superscript forms (<sup>, Unicode superscripts, or similar markup after a numeral). Fail on 1st to 9th as numerals, on 10th and above as words, and on any superscript ending.
Miss: 3rd; twelfth; 10<sup>th</sup>
Fix: third; 12th; 10th

**P6 (R6). A sequence of numbers uses one format, following the higher number.**
Why: "6th out of twelve" reads as an error.
Check, by reader: find sequences such as "X out of Y". Both use the format the higher number needs.
Miss: sixth out of 12
Fix: 6th out of 12

**P7 (R7). Fractions are words with a hyphen, never numerals with a slash.**
Why: slash fractions are ambiguous (dates, ratios) and inconsistent with prose.
Check, by script: search for digit/digit patterns and unhyphenated "two thirds", "three quarters". Ignore dates and URLs.
Miss: 2/3 of adults; two thirds of adults
Fix: two-thirds of adults

**P8 (R8). Fractions are few, not several together.**
Why: readers cannot compare several fractions at once.
Check, by reader: is there a sentence or short passage with several fractions to compare? Quote it. Several in the whole document, spread out, is not a fail.
Miss: One-half chose A, one-third chose B and one-sixth chose C.
Fix: 50% chose A, 33% chose B and 17% chose C.

**P9 (R9). Fractions have small denominators.**
Why: large denominators such as sixteenths are hard to grasp.
Check, by reader: find fractions whose denominator is large (like three-sixteenths) or that can be simplified. Fail them; a percentage may be the fix.
Miss: four-eighths of the sample
Fix: half of the sample

**P10 (R10). Decimal fractions are numerals, and a sequence of fractions and decimals uses one number format.**
Why: words for decimals are hard to read.
Check, by script: search for "point", "nought" and decimals written as words; look for sequences mixing "three-quarters" with decimals.
Miss: zero point seven five and 0.45
Fix: 0.75 and 0.45

**P11 (R11). Millions and billions are written out in lower case, and "0.xx million" is used only inside a sequence.**
Why: "m", "bn" and "Million" are inconsistent, and "0.8 million" hides a plain figure.
Check, by script: search for digits followed by m, bn, M, B, "Million", "Billion", and for "0\.\d+ million" and "0\.\d+ billion". Fail abbreviations and capitals. Fail a 0.xx million unless it sits in a list of numbers that are also given in millions.
Miss: 2.5m; 0.8 million people
Fix: 2.5 million; 800,000 people
Pass: "7.2 million, 4.3 million and 0.8 million".

**P12 (R12). Roman numerals appear only in monarchs' titles.**
Why: many readers do not read them.
Check, by script: search for words made of I, V, X, L, C, D, M (for example "Part IV", "World War II", "Phase III"). Pass only a monarch's title (King Charles III, Queen Elizabeth II).
Miss: See Annex IV.
Fix: See Annex 4.

**P13 (R13). "Number" is never abbreviated to "no" or "nos".**
Why: they can be read incorrectly, such as the word "no".
Check, by script: search for `\bNos?\b\.?` followed by a digit, and "nos".
Miss: No. 5 on the list
Fix: Number 5 on the list (or reword)

**P14 (R14). Numbers of four or more digits have commas for thousands, never spaces, except years, which have no punctuation.**
Why: consistent grouping stops misreading; years are not quantities.
Check, by script: search for `\b\d{4,}\b` and for digit groups separated by a space or thin space. A four-digit number that is a quantity needs a comma (2,548). A year has none (1995). Fail "2 548", "1 000 000" and "1,995" used as a year.
Miss: 2548 attended in 1,995.
Fix: 2,548 attended in 1995.

**P15 (R15). Sets of numbers are not placed together in one sentence.**
Why: adjacent numbers run into each other.
Check, by script: find two numerals next to each other, or a sentence with a number and another number with no words between them. Rearrange or round.
Miss: In 1961 2,543 births were recorded.
Fix: In 1961 just over 2,500 births were recorded.

**P16 (R16). No sentence starts with a numeral, except a bullet point.**
Why: a leading numeral reads as a list marker or a full stop is lost.
Check, by script: find sentence starts (after a full stop, at line start outside lists, after a heading) that begin with a digit. Bullet items are exempt. A heading or table cell is not a sentence; treat as unknown if unclear.
Miss: 52.4 million people drive a car.
Fix: The number of people who drive a car is 52.4 million.

**P17 (R17). Ranges use "to", not a hyphen or dash.**
Why: a hyphen can be read as a minus.
Check, by script: search for digit-hyphen-digit and digit en dash digit. Ignore dates, phone numbers, ISBNs and reference codes (decide by context).
Miss: Around 15-20 people attended.
Fix: Around 15 to 20 people attended.

**P18 (R18). A sequence of numbers or percentages has the same decimal places.**
Why: different places suggest different precision and make columns hard to compare.
Check, by script: find lists of decimals or percentages in one sentence, list or table column; count places for each.
Miss: 7.9%, 5% and 0.65%
Fix: 7.91%, 5.00% and 0.65%

**P19 (R19). Decimals under 1 have a leading 0.**
Why: ".6" is easily read as 6.
Check, by script: search for `(^|[^\d])\.\d`.
Miss: .6%
Fix: 0.6%

**P20. Every verdict quotes or points to its evidence.** (verdict-with-evidence)
Why: a verdict with no evidence cannot be checked or fixed.
Check, by script: each fail line has a quote and a location (line number or section). Each pass line names the search that was run and how many hits it judged. By reader: for three verdicts, does the evidence support it?
Miss: P14: fail.
Fix: P14: fail. Line 41: "2548 attended" needs "2,548".

**P21. Anything not checked is unknown, never pass.** (unknown-not-pass)
Why: a pass that rests on no check hides problems.
Check, by reader: for each pass, did a search run? If not, change it to unknown.

## Steps
1. Read the whole document once. Note code blocks, quotations, tables and bullet lists.
2. For each of P1 to P19 run its search, then judge each hit in context.
3. Write the report in this template, in order:

```
# Number style check: <document name>
Summary: <n> pass, <n> fail, <n> unknown
## P1 (R1) <statement short>: pass | fail | unknown
Evidence: <quotes with line or section, or the search run and hit count>
Fix: <suggested rewrite, for fails only>
... through P19
## Reporting
P20: pass | fail
P21: pass | fail
```

## Gotchas
- R2 is not "all single digits become words". Dates, figure and table titles and numbers that are the statistics being presented stay as numerals. Under the ONS rule, 7 March 2017, Figure 1 and 1,000 are right.
- R1 stops at 999,999. From a million up, use "2.5 million", "148 billion" (P11), not "2,500,000".
- Years have no comma (1995), but other four-digit numbers do (2,548).
- Bullet points may start with a numeral; sentences may not.
- "0.8 million" is allowed in a sequence with other numbers in millions, and nowhere else.
- Roman numerals are allowed only for monarchs: King Charles III, Queen Elizabeth II.
- "per thousand women" is the right form: generalised numbers are words, even though a rate looks precise.
- A range under 10 ("two to five") stays in words; only a range crossing 10 takes numerals.
- Source examples of correct text, which must not be flagged: "7.91%, 5.00% and 0.65%", "Around 15 to 20 people attended the event", "In 1961 just over 2,500 births were recorded", "6th out of 12", "two-thirds", "three-quarters".
- Do not invent rules from general style opinion. If a case is not covered by R1 to R19, do not fail it; list it as unknown, or leave it out.

## Before handing over
Run every check, fix what fails (in your report, not the document, unless asked), run again. Report each property P1 to P21 as pass, fail or unknown, with the evidence. Confirm the report follows the template and that no pass lacks a search behind it.
