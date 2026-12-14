name: check-number-style
description: Checks a document's prose against the ONS rules for writing numbers (numerals vs words, ranges, fractions, millions and billions, rankings, Roman numerals, thousands separators, decimals, sentence openings) and reports each violation with a quote and a fix. Use when the task asks to review, proofread, lint or check a document for number style, number formatting or the ONS or GOV.UK-style numbers guide.

## Needs
- The document text is available to read in full (file or pasted). If it is not, stop and say so.
- The document is English prose, possibly with tables and bullets. If it is another language, stop and say so.
- Rules apply to the text as written. Do not rewrite the document unless asked; report findings.

## Delivers
A report in the template below. Its properties:

**1. Every violation is reported with the rule number, an exact quote from the document, and a corrected version.**
Why: a finding the author cannot locate or act on in a minute will be ignored.
Check, by script: each finding line contains `R<number>`, a quoted string, and `->` followed by a fix. Also confirm each quote occurs verbatim in the document (grep it).
Check, by reader: for three findings, does the rule named really forbid the quoted text?
Miss: `R16 - a sentence starts with a number.`
Fix: `R16 | "52.4 million people drive a car." (para 2) -> "The number of people who drive a car is 52.4 million."`

**2. Every rule R1 to R19 has a status line: violations found, none found, or unknown.**
Why: silence is ambiguous between "clean" and "not looked at".
Check, by script: the report contains exactly one status line for each of R1..R19.
Miss: report lists only the three rules that failed.
Fix: `R7: none found (searched for digit/digit patterns; 0 hits)`.

**3. A rule that could not be decided is reported as unknown, never pass.**
Why: several rules depend on context (R2, R4, R9, R15). Calling a doubtful case a pass hides it.
Check, by reader: for each "none found", did a search or a read-through actually run? Quote what was searched.
Miss: `R2: pass` with no evidence.
Fix: `R2: unknown for "Figure 3 shows 4 cases" - 4 may relate directly to the statistics; flagged for the author.`

**4. No finding is reported for text the rules allow (false positives).**
Why: false alarms teach authors to ignore the report. Apply the exceptions listed in the rules below before reporting.
Check, by reader: for each finding, quote the exception you considered and why it does not apply.
Miss: flagging "1995" for lacking a comma, or "Figure 1" for using a numeral under ten.
Fix: not reported (R14 exempts years; R2 exempts figure and table titles).

**5. Numbers inside quotations, code, URLs, reference numbers, telephone numbers, page numbers and identifiers are excluded, and the report says so.**
Why: these rules govern prose numbers; altering quoted or identifying text changes meaning.
Check, by script: no finding quote lies inside a code span, code block, block quote or URL.
Miss: flagging `HTTP 404` or a quoted passage.
Fix: listed under "Excluded", not under findings.

## Steps
1. Read the whole document. Mark the excluded spans (property 5).
2. Extract every number token with a script where possible, e.g. `grep -nE '\b[0-9][0-9,.]*\b|\b(zero|one|two|three|four|five|six|seven|eight|nine|ten)\b'` plus patterns below, then judge each in context. Do not rely on reading alone for R7, R13, R14, R16, R17, R19; use a search.
3. Apply the rules below. Report per the template.

Rules (the source text, condensed; apply exactly)

Principle: always use numerals when presenting statistics, but use words where clarity and readability need them.

Words and numerals
- R1. Write all numbers 10 and over as numerals, up to 999,999.
- R2. Write zero to nine as words, unless technical or precise: dates, figure or table titles, or numbers relating directly to the statistics presented. Fine: "7 March 2017", "1,000", "Figure 1", "On the one hand", "the most effective of the two measures".
- R3. A range crossing the 10 boundary uses numerals: "9 to 12 respondents", not "nine to 12 respondents".
- R4. Generalised numbers are words: "hundreds of years", "in their thousands", "per thousand women".

Rankings
- R5. First to ninth as words, then numerals: "first", "10th". No superscript "st/nd/rd/th" (check for `<sup>`, Unicode superscripts, or formatted superscript).
- R6. A sequence of numbers uses one format, following the higher number: "6th out of 12" (not "sixth out of 12").

Fractions
- R7. Fractions are words, hyphenated: "two-thirds", "three-quarters". Never "2/3" or "3/4" in prose.
- R8. Avoid many fractions close together (hard to compare).
- R9. Avoid large denominators ("three-sixteenths"); simplify or use a percentage.
- R10. Decimal fractions are numerals; a sequence of fractions and decimals uses the same format: "0.75 and 0.45".

Millions and billions
- R11. Write "million" and "billion" out, lower case (not "m", "bn", "Million"). Do not write "0.xx million" for numbers under 1 million unless within a sequence of such numbers: "2.5 million", "148 billion", "7.2 million, 4.3 million and 0.8 million" is fine.

Roman numerals
- R12. No Roman numerals except a monarch's title: "King Charles III", "Queen Elizabeth II" are fine; "Phase II", "Appendix IV" are violations.

Formatting
- R13. No abbreviations of "number": "no", "no.", "nos", "No." before a figure. (Fix: "number".) Do not flag "no" meaning the negative.
- R14. Commas separate thousands from four digits up ("2,548", "100,000"); never spaces or none. Years have no punctuation: "1995". Flag "2548", "100 000", "1,995" as a year. A four-digit non-year with no comma is a violation.
- R15. Avoid putting sets of numbers together in a sentence. Fine: "In 1961 just over 2,500 births were recorded." Not: "In 1961 2,543 births were recorded."
- R16. Do not start a sentence with a numeral (bullet points are exempt). Rearrange: "The number of people who drive a car is 52.4 million", not "52.4 million people drive a car". Check each sentence start, including after headings and in table cells holding sentences.
- R17. No hyphen or dash for ranges; use "to": "Around 15 to 20 people". Flag "15-20", "15–20". Not flagged: dates written as ISO, phone numbers, identifiers, minus signs.

Decimals
- R18. Use the same number of decimal places throughout a list or sequence of numbers or percentages: "7.91%, 5.00% and 0.65%", not "7.91%, 5% and 0.65%".
- R19. Put a 0 before the decimal point: "0.6%", not ".6%". Search `(^|[^0-9])\.[0-9]`.

Report template (copy this structure)
```
# Number style report: <document name>
Excluded: <spans skipped and why, or "none">
## Findings
R<n> | "<exact quote>" (<location>) -> "<fix>"
...
## Rule status
R1: <n found | none found (how searched) | unknown (why)>
... through R19
## Summary
<count of findings; count of unknown>
```

## Gotchas
- R2 and R1 interact: "10" must be a numeral, "3" in running prose is "three", but "3 respondents" next to "12 respondents" in a comparison is R3/R6 territory (use numerals). Decide by the surrounding sentence.
- R2 exempts numbers tied directly to the statistics being presented, so "4 per cent" or "3 cases out of 20" in a results sentence is usually fine. Report unknown rather than fail when unclear.
- R14 exempts years only. "2,019" as a year and "10000" as a quantity are both violations; "1995" is not.
- R16 applies to sentence starts only. Bullets are exempt; a numbered heading such as "2 Methods" is not a sentence.
- R11 forbids "0.8 million" except in a sequence with other "million" figures; "800,000" is the fix when it stands alone.
- A fraction such as "1/2" inside a date, URL, ratio or reference code is not an R7 violation.
- "One" used as a pronoun ("one of the reasons") is a word, not a number; do not flag it.

## Before handing over
Run every check above: confirm each quote occurs verbatim, each of R1..R19 has a status line, each finding has rule, quote and fix, and no finding sits in an excluded span. Fix what fails and run again. Then add a final line reporting properties 1 to 5 each as pass, fail or unknown, with the evidence.
