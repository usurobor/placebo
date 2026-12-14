---
name: plain-language-short-simple-check
description: Check a document against six plain-language rules on short, simple writing (unnecessary words, modifiers, doublets, consistent terms) and report each violation with a fix.
---

# Check a document against the "Short and simple" rules

You are given a document to check. Read all of it, then report where it breaks the rules below. The rules come from the US government plain-language guidance (Digital.gov, "Short and simple"). Their aim: choose simple, clear words and the active voice so readers understand.

Do not rewrite the whole document. Report findings; suggest a short fix for each.

## The rules

**R1. Every word must earn its place.** Ask of each word or phrase: "Do you need it?" "Does it provide value?" Flag words and phrases that add nothing.

**R2. Cut excess words with pronouns, active voice, and base verbs, and by dropping unnecessary modifiers.** Flag passive voice where active is clearer, noun forms where a base verb works (for example "make a decision" instead of "decide"), and modifiers that add nothing.
- Example: in "HUD and FAA issued a joint report", "joint" is not needed.
- Example: in "this information is really critical", "really" is not needed.

**R3. Omit information the audience does not need.** Unnecessary words waste the reader's time. Writing should read like a conversation. Flag passages, details, or sentences the intended audience has no need for. This is a judgement call: identify the audience first, and flag only content that clearly does not serve them.

**R4. Cut excess modifiers** such as absolutely, actually, completely, really, quite, totally, very (and similar: particularly, somewhat). They are usually unnecessary and may be nonsensical.
- "Their claim was absurd." not "Their claim was totally unrealistic."
- "It is difficult to reconcile the differing views expressed by the management team." not "It is particularly difficult to reconcile the somewhat differing views..."
- "Disclosing all facts is important to creating an accurate picture of the Agency's financial position." not "Total disclosure of all facts is very important to make sure we draw up a total and completely accurate picture..."

**R5. Remove doublets and triplets**: pairs or triples of words that repeat the same concept. Keep one.
- "Due" not "due and payable"
- "Stop" not "cease and desist"
- "Either knowledge or information" not "knowledge and information"
Other typical cases: null and void, full and complete, each and every, terms and conditions (when one term does the job), any and all. Only flag when the words truly say the same thing; two words with distinct meanings are fine.

**R6. Use one term for one concept, throughout.** Do not swap in synonyms for variety. If the document says "senior citizens", it must not later say "the elderly"; a changed term makes the reader wonder whether a different group is meant. Writers are communicating requirements and how-to information, not creating literature. Flag any concept, group, object, or action named by two or more different terms, and name the term to keep (usually the first or most frequent).

## How to check

1. Read the whole document once to learn its subject and audience.
2. Go through it paragraph by paragraph for R1 to R5. Quote the exact words.
3. Then do a separate pass for R6: list the key nouns and actions and look for variant names for the same thing. This needs the whole document, so do it last.
4. Do not flag a word that carries meaning. A modifier that changes the facts (for example "joint" where the report truly is one of two kinds, or "very" inside a quotation, a title, or a legal definition) is not a violation. Leave quoted material and fixed legal or technical terms alone, and note this if it affects a finding.
5. Do not invent violations to fill the report. If the document is clean, say so.

## Report format

Start with one line: the document's verdict ("No violations found" or "N violations found") and the audience you assumed.

Then list each finding as:

- **Rule** (R1 to R6) | **Location** (section, paragraph, or line) | **Quote** (the exact text) | **Fix** (the shorter or consistent wording)

Group findings by rule, in order R1 to R6. Where one phrase breaks two rules (for example a modifier that is also an unnecessary word), report it once under the most specific rule (R4 over R1/R2; R5 over R1).

For R6, give one finding per concept, listing every variant term found and where, and the term to keep.

End with a short count of findings per rule. Add no other commentary.
