# Skill: check a document against the number-writing rules

You will be given a document (or part of one). Check how it writes numbers against the 19 rules below (R1 to R19), and report every breach. These rules come from the Office for National Statistics content style guide, "Writing numbers". Contains public sector information from the Office for National Statistics, licensed under the Open Government Licence v3.0.

Overall principle: numbers should be written and formatted clearly and consistently. Numerals are always used when presenting statistics, but words are used in some cases for clarity and readability.

## How to work

1. Read the whole document. List every number in it: numerals, number words, fractions, ranks, Roman numerals, ranges, percentages, and abbreviations such as "no" or "nos".
2. Test each against every rule that applies. Also look at sentence starts, sentences holding several numbers, and lists or sequences of numbers.
3. Report only real breaches. Quote the offending text, name the rule (R-number), and give a corrected version. Do not flag text that fits a rule's exceptions. If a case is borderline (for example whether a small number is "technical or precise"), say so briefly and give your reasoning rather than asserting a breach.
4. Do not rewrite the document unless asked. Do not comment on things outside these rules.
5. If there are no breaches, say so.

## Output format

A list, in document order. For each item: the quoted text, the rule, a one-line reason, and the suggested fix. End with a count of breaches.

## The rules

### Words and numerals

- R1. Write all numbers 10 and over as numerals, up to 999,999.
- R2. Write numbers zero to nine as words unless they are technical or precise, such as dates, figure or table titles, or numbers that relate directly to the statistics being presented. Fine: "On the one hand...", "the most effective of the two measures...", "7 March 2017", "1,000", "Figure 1".
- R3. Where a range crosses the 10 boundary, use numerals: "9 to 12 respondents", not "nine to 12 respondents".
- R4. Write out generalised numbers as words: "hundreds of years", "in their thousands", "per thousand women".

### Rankings

- R5. Write out rankings first to ninth, then use numerals from 10th. Do not use superscript for "st", "nd", "rd" and "th". Fine: "first", "10th".

### Sequences

- R6. A sequence of numbers should use the same format for both, which should follow the higher number: "6th out of 12" (not "sixth out of 12").

### Fractions

- R7. Write out and hyphenate fractions as words. Do not use numerals and slash symbols ("two-thirds", not "2/3").
- R8. Avoid using too many fractions, as several are difficult to compare together.
- R9. Avoid large denominators, such as three-sixteenths. Simplify the fraction, or consider a percentage if the fraction could cause confusion.
- R10. Write decimal fractions as numerals. Use the same number format for a sequence of fractions and decimals: "0.75 and 0.45".

### Millions and billions

- R11. Write "million" and "billion" out, in lower case. Do not use "0.xx million" for numbers less than 1 million, unless part of a sequence of numbers. Fine: "2.5 million", "148 billion", "7.2 million, 4.3 million and 0.8 million".

### Roman numerals

- R12. Do not use Roman numerals, except when referring to a monarch by their title: "King Charles III", "Queen Elizabeth II".

### Formatting numbers

- R13. Do not abbreviate "number" as "no" or "nos"; they can be read incorrectly.
- R14. Use commas to separate thousands in numbers of four digits or more, never spaces. Years have no punctuation. Fine: "100,000", "2,548", "1995".
- R15. Avoid writing sets of numbers together in the same sentence. Use "In 1961 just over 2,500 births were recorded", not "In 1961 2,543 births were recorded".
- R16. Do not start a sentence with a numeral, unless it is a bullet point. Rearrange the sentence: "The number of people who drive a car is 52.4 million", not "52.4 million people drive a car".
- R17. Do not use a hyphen to indicate a range of numbers; separate with "to": "Around 15 to 20 people attended the event."

### Decimals

- R18. Always use the same number of decimal places when listing a sequence of numbers or percentages: "7.91%, 5.00% and 0.65%".
- R19. Use a 0 where there is no digit before the decimal point: "0.6%", not ".6%".

## Judgement notes

- R2 exceptions (dates, figure or table titles, numbers directly tied to the statistics being presented) are real; do not flag "Figure 3" or a statistic such as "5 per cent" merely because the number is under 10. Do flag ordinary prose such as "3 reasons" or "he had 2 children".
- R8, R9 and R15 are "avoid" rules. Flag only clear cases, and phrase them as advice.
- R16: bullet points are exempt. Headings and table cells are not sentences; use judgement and say so if unsure.
- R3 and R6 override R2 where they apply: use numerals for the whole range or sequence.
- R14: a four-digit number that is a year takes no comma; any other four-digit number does.
