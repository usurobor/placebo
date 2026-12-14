# Skill: check a document against the number-writing rules

Purpose: find every place where a document breaks the rules for writing numbers (based on the Office for National Statistics content style guide, "Writing numbers", Open Government Licence v3.0). Report each break with a locator and a fix. Do not rewrite the document.

## How to work

1. Read the whole document. Number the lines as you read so every finding can carry a line number.
2. List every number in it: numerals, number words, fractions, ranks, ranges, Roman numerals, "no."/"nos", percentages, decimals, "million"/"billion".
3. Check each number against every property below. Rule ids R1 to R19 are the ids to use in the report.
4. Skip quoted material, code, URLs, telephone numbers, page numbers, signs and superscript conventions (not covered here). Mention a skipped quote only if its use of numbers looks like the author's own.
5. Where a rule has an exception, apply it before flagging. When unsure, report it as "doubtful" with the reason, not as a break.

## Report format

Every finding is one line, with a locator a reader can follow in under a minute:

`line N | Rn | "exact quoted text" | fix: "corrected text"`

Quote the text exactly as it appears. A finding with no line number and quote is not a finding. End with a count per rule and the total. If nothing is wrong, say "No breaks found" and state how many numbers you checked. Do not invent breaks to look thorough, and do not list things that pass.

## Properties

Each property is a statement the finished document should satisfy, why it matters, how to check it, one real miss and its fix.

### Words and numerals

**R1. Numbers 10 and over, up to 999,999, are numerals.**
Why: mixed forms slow reading and look inconsistent.
Check: reader finds number words for 10 to 999,999 ("twelve", "forty", "two hundred").
Miss: "twelve respondents replied" -> Fix: "12 respondents replied".

**R2. Zero to nine are words, unless technical or precise.**
Exceptions that stay numerals: dates, figure or table titles ("Figure 1"), and values that relate directly to the statistics being presented (e.g. "1,000", a measured value, an item in a data table or statistic).
Why: small numbers in running prose read better as words, while precise values must stay exact.
Check: reader finds numerals 0 to 9 in ordinary prose that are not dates, titles or statistics. Idioms such as "on the one hand" and "the most effective of the two" must be words.
Miss: "There are 3 main measures" -> Fix: "There are three main measures".

**R3. A range that crosses the 10 boundary uses numerals for both ends.**
Why: one format within a range avoids a jarring mix.
Check: reader finds ranges like "nine to 12".
Miss: "nine to 12 respondents" -> Fix: "9 to 12 respondents".

**R4. Generalised numbers are words.**
Why: vague amounts are not data and look false as numerals.
Check: reader finds numerals used loosely ("100s of years", "1000s of people", "per 1000 women").
Miss: "per 1,000 women" in a generalised sense -> Fix: "per thousand women". Do not flag an exact statistic.

### Rankings, sequences

**R5. Rankings first to ninth are words; tenth onward are numerals ("10th"), with no superscript "st", "nd", "rd", "th".**
Why: consistent with R1 and R2, and superscript fails in plain text.
Check: script or reader finds "1st" to "9th", "tenth" and above in words, or superscript ordinals (<sup>, or characters like ˢᵗ, ⁿᵈ, ʳᵈ, ᵗʰ).
Miss: "3rd place", "the tenth year" -> Fix: "third place", "the 10th year".

**R6. Numbers in a sequence share one format, which follows the higher number.**
Why: mixed forms in one phrase look like an error.
Check: reader finds a sequence (e.g. "6th out of 12", "3 of 12") where forms differ.
Miss: "sixth out of 12" -> Fix: "6th out of 12".

### Fractions

**R7. Fractions are written as hyphenated words, never numerals with a slash.**
Why: "3/4" can be read as a date or a ratio.
Check: script searches for digit/digit patterns that are fractions (not dates, not "and/or" or units like km/h); reader finds unhyphenated word forms ("two thirds").
Miss: "3/4 of adults" -> Fix: "three-quarters of adults".

**R8. A passage does not pile up several fractions.**
Why: fractions are hard to compare side by side.
Check: reader flags three or more fractions in one paragraph, or two or more compared in one sentence.
Miss: "one-half, one-third and one-fifth said yes, no and maybe" -> Fix: use percentages.

**R9. Denominators are small and fractions are simplified; use a percentage if confusing.**
Why: "three-sixteenths" cannot be grasped quickly.
Check: reader finds large denominators (such as sixteenths, or anything beyond about tenths) or unsimplified fractions ("two-fourths").
Miss: "three-sixteenths of the sample" -> Fix: "19% of the sample".

**R10. Decimal fractions are numerals, and a sequence of fractions and decimals uses one format.**
Why: mixing forms in a list blocks comparison.
Check: reader finds decimals in words ("nought point five"), or a sequence mixing a decimal with a word fraction.
Miss: "0.75 and three-quarters" -> Fix: "0.75 and 0.45" style, one format throughout.

### Millions and billions

**R11. "million" and "billion" are written out in lower case, and "0.xx million" is not used for amounts under one million unless in a sequence of millions.**
Why: "m", "bn", "Million" are ambiguous or inconsistent, and "0.4 million" hides a simple number.
Check: script finds "\d\s?(m|mn|bn|M|B)\b" used as million/billion, and capitalised "Million"/"Billion" mid-sentence; reader finds "0.x million" outside a sequence.
Miss: "2.5m people" and "0.4 million people" -> Fix: "2.5 million people" and "400,000 people". Allowed: "7.2 million, 4.3 million and 0.8 million".

### Roman numerals

**R12. Roman numerals appear only in a monarch's title.**
Why: many readers do not read them fluently.
Check: script finds Roman numeral tokens (I, II, III, IV, V, VI ... XX etc.) and reader decides whether they follow a monarch's name.
Miss: "Table IV" or "Phase II" -> Fix: "Table 4", "Phase 2". Allowed: "King Charles III", "Queen Elizabeth II". Beware false hits such as the pronoun "I".

### Formatting numbers

**R13. "number" is never abbreviated as "no" or "nos".**
Why: it can be read as the word "no".
Check: script finds "\bNos?\b\.?" followed by a digit, or "no." before a number.
Miss: "No. of cases" -> Fix: "Number of cases".

**R14. Numbers of four or more digits have comma thousands separators, never spaces; years have no punctuation.**
Why: spaces and missing commas break in line wraps and misread.
Check: script finds 4+ digit numbers without commas (excluding years, and codes or identifiers), and groups separated by spaces or thin spaces ("10 000"); years written "1,995" or "1 995".
Miss: "2548 births", "100 000" -> Fix: "2,548 births", "100,000". "1995" is correct.

**R15. A sentence does not put two sets of numbers side by side.**
Why: adjacent numbers merge and confuse.
Check: reader finds a numeral directly followed by another numeral across a clause boundary.
Miss: "In 1961 2,543 births were recorded" -> Fix: "In 1961 just over 2,500 births were recorded".

**R16. A sentence does not begin with a numeral, except a bullet point.**
Why: a numeral at sentence start reads as a list item or a fragment.
Check: script finds sentence starts (after ". ", "? ", "! ", or paragraph and heading starts that are not bullets) with a digit; reader confirms it is a sentence and not a bullet, table cell or heading.
Miss: "52.4 million people drive a car." -> Fix: "The number of people who drive a car is 52.4 million."

**R17. Ranges use "to", not a hyphen or dash.**
Why: a hyphen can be read as a minus sign or a negative number.
Check: script finds digit-hyphen-digit or digit-en-dash-digit that is a range (not a date, phone number, ISO code, page range in a citation, or score).
Miss: "15-20 people attended" -> Fix: "15 to 20 people attended".

### Decimals

**R18. A sequence of numbers or percentages has the same number of decimal places throughout.**
Why: unequal precision hides which numbers are comparable.
Check: reader or script lists each run of numbers or percentages in a sentence, list or column and compares decimal places.
Miss: "7.9%, 5% and 0.65%" -> Fix: "7.91%, 5.00% and 0.65%".

**R19. A number below one has a 0 before the decimal point.**
Why: ".6" is easily read as "6".
Check: script finds a decimal point not preceded by a digit, as in "(^|[^0-9])\.\d".
Miss: ".6% of cases" -> Fix: "0.6% of cases".

## Pitfalls

- Do not flag a number just for being a numeral inside a table, chart title, date, reference, or statistic; R2 permits it.
- A heading or bullet starting with a numeral is not an R16 break.
- Rankings and fractions interact with R1 and R2: "two-thirds" and "first" are correct as words.
- Check each rule separately; one number can break several rules, and each break is its own line.
- Re-read the document once after reporting to catch numbers you listed but never checked.
