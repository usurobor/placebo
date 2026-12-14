---
name: plain-language-short-simple-check
description: Use when asked to check, review, audit or lint a document (policy, guide, notice, web page, email, report, README) against the plain-language "Short and simple" rules from Digital.gov, or to find wordiness, filler modifiers, doublets and inconsistent terms in it. Not for grammar or spelling proofreading, fact checking, tone, or rewriting from scratch unless asked.
---

# Check a document against the "Short and simple" rules

Goal: read the document and report every place it breaks one of six rules (R1 to R6), each with a quote, the rule, and a suggested fix. Report only; do not edit the document unless asked. No script or linter exists for these rules, so apply them by reading, using the concrete tests below so a second reader would agree.

Main pitfall: over-flagging. These rules target words that add nothing. Do not flag a word that changes meaning (for example "very" inside a quoted title, or "joint" when the point is that two agencies co-authored). If cutting the word loses information, it is not a finding.

## Procedure

1. Read the whole document once. Note the key terms it uses for people, things and actions (needed for R6).
2. Go through it again, paragraph by paragraph, applying the rules below.
3. Report using the format at the end. If the document is missing or unreadable, stop and say so; do not guess at its content.

## The rules and how to test each

**R1. Every word must earn its place.** Test: delete the word or phrase; if the meaning is unchanged, flag it. Ask "Do you need it? Does it provide value?" Typical hits: "in order to" (use "to"), "it should be noted that", "at this point in time".

**R2. Use pronouns, active voice and base verbs; drop unnecessary modifiers.** Flag passive constructions where an active one is shorter and the actor is known ("A report was issued by HUD" becomes "HUD issued a report"). Flag noun forms of verbs where a plain verb works ("make a determination" becomes "determine"). Flag redundant modifiers: "joint" in "HUD and FAA issued a joint report", "really" in "really critical".

**R3. Omit what the audience does not need.** Flag sentences or passages the intended reader would not use: background, caveats or detail with no bearing on what they must know or do. This is a judgment call, so name the audience you assumed and mark these findings "judgment". Do not flag these unless you can say why the reader does not need it.

**R4. Cut intensifier modifiers.** Flag absolutely, actually, completely, really, quite, totally, very, and similar (particularly, somewhat). Reference pairs (Say / Instead of):
- "Their claim was absurd." / "Their claim was totally unrealistic."
- "It is difficult to reconcile the differing views expressed by the management team." / "It is particularly difficult to reconcile the somewhat differing views..."
- "Disclosing all facts is important to creating an accurate picture of the Agency's financial position." / "Total disclosure of all facts is very important to make sure we draw up a total and completely accurate picture..."

**R5. Remove doublets and triplets.** Flag two or three words joined by "and"/"or" that say the same thing. Reference pairs:
- "Due" / "Due and payable"
- "Stop" / "Cease and desist"
- "Either knowledge or information" / "Knowledge and information"
Do not flag pairs that name two different things ("rights and duties" where both matter).

**R6. Use one term per concept, throughout.** List the terms used for each concept. Flag a concept that gets two or more names (for example "senior citizens" in one place and "the elderly" in another, or "applicant" then "claimant" for the same person). Do not suggest synonyms for variety; the reader may wonder if a new term means a new thing. Quote each variant with its location and recommend the one used most (or the clearest).

## Report format

Start with a one-line verdict: number of findings per rule (for example "R1: 4, R2: 2, R3: 0, R4: 5, R5: 1, R6: 1"). Then one entry per finding:

- Location (section, heading or line number)
- Quote (the exact text, short)
- Rule (R1 to R6)
- Fix (the shortened text, or "delete")

Group by rule. For R6, give one entry per concept listing all variants and where they appear. Mark R3 entries "judgment". If there are no findings for a rule, say "none" rather than omitting it. Do not pad the report with praise or general writing advice.

## Example

Input sentence: "It is really important that the application be completed and submitted in order to receive a determination."

Findings:
- "really" (R4): delete.
- "completed and submitted" (R5, if the two mean the same here): "submitted".
- "in order to" (R1): "to".
- "receive a determination" (R2): "be decided", or name the actor: "we decide".
- Fix: "The application must be submitted for us to decide." (Check the rewrite still says who acts; if the document has no actor, keep the passive and note it.)

Counter-example, do not flag: "The panel reached a very specific conclusion" inside a direct quotation. Quoted text is not the author's wording; leave it, or mention it once as quoted.
