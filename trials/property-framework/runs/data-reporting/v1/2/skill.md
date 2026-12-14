# Checking documents against the ONS rules for writing numbers

Purpose: find every place where a document breaks the Office for National Statistics (UK) style rules for writing numbers, so the writer can fix it.

Source of the rules: ONS service manual, "Writing numbers" (https://service-manual.ons.gov.uk/content/numbers/writing-numbers), Open Government Licence v3.0. Contains public sector information from the Office for National Statistics. The rules below are numbered R1 to R19; cite these numbers in findings.

Overall aim: numbers are written clearly and consistently. Statistics are always numerals, but words are used in some places for clarity and readability.

## How to check

1. Read the whole document. Scan for every number, whether written as digits or words, plus ordinals, fractions, ranges, percentages and Roman numerals.
2. For each property below, run the script check if you can (a regular expression or small script over the text is fine), then the reader check. Scripts only find candidates; you decide whether each is a real breach, using the exceptions stated in the rules.
3. Report each breach as: rule number, exact quoted text, where it is (heading, section, paragraph or line number), and the corrected wording. Quote the text exactly so the writer can find it in under a minute. Do not report a breach you cannot quote.
4. Do not flag text that follows a rule or its stated exception. Do not edit the document unless asked; report only.
5. End with a count of breaches per rule, or "no breaches found" with the properties you checked.

## The properties

### P1. Numbers 10 and over are numerals, and zero to nine are words, except where technical or precise (R1, R2, R3, R4)

The rules:
- R1. Write all numbers 10 and over as numerals, up to 999,999.
- R2. Write numbers zero to nine as words unless they are technical or precise, such as dates, figure or table titles, or relate directly to the statistics being presented. Examples of correct use: "On the one hand...", "This is the most effective of the two measures...", "7 March 2017", "1,000", "Figure 1".
- R3. Where a range crosses the 10 boundary, use numerals: "9 to 12 respondents", not "nine to 12 respondents".
- R4. Write out generalised numbers as words: "hundreds of years", "in their thousands", "per thousand women".

Why: mixed styles make a text look inconsistent, and words for statistics or numerals for loose, non-statistical uses hurt readability.

Verify:
- By script: find digit runs 0 to 9 standing alone and spelled-out numbers ten and above (ten, eleven ... ninety, hundred up to 999,999 written in words). List each as a candidate. Find ranges such as "nine to 12" that mix words and numerals across 10.
- By reader: for each candidate decide whether it is a statistic or precise value (numeral allowed, for example "5 per cent of respondents", a date, "Table 3") or a loose use (word required, for example "one of the two measures"). Check that generalised amounts ("hundreds", "thousands") are words, not "100s".

Miss: "Nine to 12 respondents said they had 3 children, and the sample covered twelve regions."
Fix: "9 to 12 respondents said they had three children, and the sample covered 12 regions." (If "3 children" is the statistic being presented, the numeral is allowed under R2.)

### P2. Rankings and sequences are formatted by the stated pattern (R5, R6)

The rules:
- R5. Write out rankings first to ninth, then use numerals ("first", "10th"). Do not use superscript for "st", "nd", "rd" and "th".
- R6. A sequence of numbers uses the same format for both, which follows the higher number: "6th out of 12".

Why: a reader meets rankings and paired numbers together, and a mix such as "sixth out of 12" or a superscript suffix reads as inconsistent and renders badly.

Verify:
- By script: find ordinals written with digits (1st to 9th) and written-out ordinals tenth and above; find superscript markup (`<sup>`, Unicode superscripts, `^th`) next to numbers; find "X out of Y" and "X of Y" patterns where one is a word and the other a numeral.
- By reader: confirm each pair in a sequence uses one format, matching the higher number.

Miss: "She finished 3rd, and the team came eleventh; the school ranked sixth out of 12."
Fix: "She finished third, and the team came 11th; the school ranked 6th out of 12."

### P3. Fractions are words, hyphenated, few and simple (R7, R8, R9)

The rules:
- R7. Write out and hyphenate fractions as words ("two-thirds", "three-quarters"). Do not use numerals and slash symbols.
- R8. Avoid using too many fractions, as it is difficult to compare several together.
- R9. Avoid large denominators, such as three-sixteenths. Always simplify the fraction, or consider using a percentage if the fraction could cause confusion.

Why: "2/3" can be read as a date or a ratio, and several fractions in a row cannot be compared quickly.

Verify:
- By script: find `\d+/\d+` patterns (exclude dates, URLs and ratios that are clearly not fractions) and unhyphenated fraction words such as "two thirds". Count fractions per paragraph.
- By reader: decide whether a paragraph has too many fractions to compare, whether a denominator is large (for example sixteenths), and whether a fraction is simplified.

Miss: "About 2/3 of adults and three sixteenths of children took part."
Fix: "About two-thirds of adults and 19% of children took part." (Percentage used because three-sixteenths has a large denominator.)

### P4. Decimal fractions are numerals, and millions and billions follow the stated form (R10, R11)

The rules:
- R10. Write out decimal fractions as numerals. Use the same number format for a sequence of fractions and decimals: "0.75 and 0.45".
- R11. Write "million" and "billion" out, in lower case ("2.5 million", "148 billion"). Do not use "0.xx million" for numbers less than 1 million, unless part of a sequence of numbers: "7.2 million, 4.3 million and 0.8 million".

Why: abbreviations and capitals vary between writers, and "0.4 million" hides a number that is simply 400,000.

Verify:
- By script: find "m", "mn", "bn", "M", "B", "Million", "Billion" attached to numbers; find "0.\d+ million" and "0.\d+ billion"; find decimals written as words ("point five").
- By reader: for each "0.xx million", decide whether it sits in a sequence with other millions (allowed) or stands alone (breach).

Miss: "Sales were 2.5m in 2020 and 0.4 Million in 2021."
Fix: "Sales were 2.5 million in 2020 and 400,000 in 2021."

### P5. Roman numerals and "no" abbreviations are absent, and ranges use "to" (R12, R13, R17)

The rules:
- R12. Do not use Roman numerals, except when referring to a monarch by their title ("King Charles III", "Queen Elizabeth II").
- R13. Do not use abbreviations of "number", such as "no" or "nos". They can be read incorrectly.
- R17. Do not use a hyphen to indicate a range of numbers; separate with "to": "Around 15 to 20 people attended the event."

Why: Roman numerals, "no." and hyphenated ranges are each read wrongly by some readers (a hyphen can also be a minus sign or a negative number).

Verify:
- By script: find standalone Roman numeral tokens (I, II, III, IV, V ... with word boundaries, checking context), "No.", "no.", "Nos", "nos" before digits, and number-hyphen-number or number-en-dash-number patterns.
- By reader: allow Roman numerals only after a monarch's title; allow hyphens that are not ranges (phone numbers, ISBNs, dates in codes, compound modifiers such as "5-year-old").

Miss: "See Table IV; No. 12 of 15-20 entries was withdrawn."
Fix: "See Table 4; number 12 of 15 to 20 entries was withdrawn."

### P6. Thousands separators are commas, and years have no punctuation (R14)

The rule:
- R14. Use commas to separate thousands in numbers of four digits or more, and never spaces (except when writing years, which have no punctuation): "100,000", "2,548", "1995".

Why: spaces and missing commas make long numbers hard to read and can split one number into two when text wraps.

Verify:
- By script: find digit runs of four or more digits without commas that are not four-digit years; find numbers with spaces or thin spaces or points as thousands separators ("2 548", "2.548" where thousands are meant); find years written with a comma ("1,995").
- By reader: decide whether a four-digit number is a year or a quantity; check that quantities such as "2548" have commas.

Miss: "Around 2548 people lived there in 1,995, and 100 000 visited."
Fix: "Around 2,548 people lived there in 1995, and 100,000 visited."

### P7. Sentences handle numbers cleanly (R15, R16)

The rules:
- R15. Avoid writing sets of numbers together in the same sentence. Use "In 1961 just over 2,500 births were recorded", not "In 1961 2,543 births were recorded".
- R16. Do not start a sentence with a numeral, unless it is a bullet point. Rearrange the sentence: "The number of people who drive a car is 52.4 million", not "52.4 million people drive a car".

Why: two numbers side by side run together and read as one; a sentence opening with a digit is easy to miss and breaks the rhythm of the text.

Verify:
- By script: find sentences whose first character is a digit; find two numerals separated only by a space or by a few words with no punctuation ("In 1961 2,543").
- By reader: confirm adjacent numbers are separated by rewording; confirm bullets are the only place a sentence may start with a numeral (a heading is not a sentence, but note it as low priority).

Miss: "52.4 million people drive a car. In 1961 2,543 births were recorded."
Fix: "The number of people who drive a car is 52.4 million. In 1961 just over 2,500 births were recorded."

### P8. Decimals are consistent and complete (R18, R19)

The rules:
- R18. Always use the same number of decimal places when listing a sequence of numbers or percentages.
- R19. Use a 0 where there is no digit before the decimal point: "0.6%", not ".6%". Correct sequence: "7.91%, 5.00% and 0.65%".

Why: uneven decimal places make values look as if they have different precision and make columns and lists hard to compare, and ".6" can be misread.

Verify:
- By script: find decimals with no digit before the point (`(?<![\d])\.\d`); for each list or sentence with several decimal or percentage values, compare the count of decimal places.
- By reader: decide which values form a sequence (same list, same sentence, same comparison) and check they share decimal places. Whole numbers inside such a sequence should also match ("5.00%", not "5%").

Miss: "Rates were 7.91%, 5% and .65%."
Fix: "Rates were 7.91%, 5.00% and 0.65%."

## Notes on judgement

- R2 and R1 depend on judgement: numerals for zero to nine are allowed for dates, figure or table titles, and numbers that relate directly to the statistics being presented. When unsure, report it as "possible" and say why.
- Rule numbers in P1 to P8 are the only ones to cite: R1 to R19. Every rule is covered above (R1-R4 in P1, R5-R6 in P2, R7-R9 in P3, R10-R11 in P4, R12, R13, R17 in P5, R14 in P6, R15-R16 in P7, R18-R19 in P8).
- Quoted examples, code blocks and titles of other works should be reported only if the document itself is meant to follow the rules there; otherwise skip them and say so.
