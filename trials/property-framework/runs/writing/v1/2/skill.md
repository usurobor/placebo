# Skill: check a document against the "Short and simple" plain-language rules

Purpose: find the places where a document breaks six plain-language rules (from the U.S. GSA Digital.gov guide "Short and simple", https://digital.gov/guides/plain-language/principles/short-simple, public domain, retrieved 13 December 2026). The rules aim at short, simple, clear words and the active voice.

You are handed a document. You report violations. You do not rewrite the whole document unless asked. Each finding gets a rule number, a quote, and a fix.

## How to work

1. Read the whole document once. Note the terms it uses for its main people, things and ideas (needed for R6).
2. Go through R1 to R6 below. For each, run its checks. Script checks can be done with a search (grep or equivalent) if you have a shell; otherwise do them by reading. Reader checks need your judgment.
3. Quote the exact words of every violation, with a locator the author can find in under a minute: heading or section, and line or paragraph number.
4. Report in the format at the end. Report only real violations. If a rule has none, say "no violations found" for it. Do not invent findings to fill the list.

Judgment calls: flag a modifier or word only if deleting or replacing it leaves the meaning intact. If it carries meaning (for example "very" inside a quoted source, a legal term of art, or a defined term), do not flag it. Quoted material from others, code, and titles of cited works are out of scope.

## Properties

### R1. Every word in the document earns its place

Why: wordy, dense construction is one of the biggest problems in government writing. Long sentences with many phrases and clauses confuse the reader.

Verify:
- By script: list sentences over 30 words and sentences with three or more clauses joined by commas, "and", "which", "that"; each is a candidate to inspect.
- By reader: for each candidate, and for a sample of other sentences, ask "Do you need it?" and "Does it provide value?" of each word. Flag words or phrases that can be deleted with no loss of meaning.

Miss: "Total disclosure of all facts is very important to make sure we draw up a total and completely accurate picture of the Agency's financial position."
Fix: "Disclosing all facts is important to creating an accurate picture of the Agency's financial position."

### R2. Unnecessary modifiers are cut, and pronouns, active voice and base verbs are used to cut excess words

Why: these are the main tools for trimming excess words. A modifier that adds nothing makes the reader work for no gain.

Verify:
- By script: search for passive constructions (a form of "to be" plus a past participle, such as "was issued", "is required") and for noun forms of verbs ("make a decision", "give consideration to", "conduct an investigation of").
- By reader: for each hit, decide whether an active sentence or a base verb ("decide", "consider", "investigate") says the same thing in fewer words. Also flag adjectives or adverbs that repeat what the noun or verb already says.

Miss: "HUD and FAA issued a joint report." ("joint" adds nothing.) Also: "This information is really critical." ("really" adds nothing.)
Fix: "HUD and FAA issued a report." / "This information is critical."

### R3. Information the audience does not need is left out

Why: unnecessary words waste the audience's time. Good writing is like a conversation: it gives the reader what they need and nothing else.

Verify:
- By reader: identify who the audience is (from the document or its stated purpose; if unstated, say so in the report). For each paragraph ask whether that audience needs it to act or understand. Flag paragraphs or sentences that serve only the writer (background nobody asked for, internal history, repeated points).
- By reader: where the document is by a subject matter expert and dense with specialist detail, note whether it reads from the audience's perspective; recommend that someone outside the field read it.

Miss: a paragraph describing how the team came to choose a form layout, in a document telling applicants how to fill in the form.
Fix: delete the paragraph, or move it to a document for the team.

### R4. The filler modifiers absolutely, actually, completely, really, quite, totally and very are absent unless they carry meaning

Why: these words are rarely necessary and can be nonsensical (something cannot be "totally unrealistic" more than it is "unrealistic"). They dilute the sentence.

Verify:
- By script: search, case-insensitive, whole word, for: absolutely, actually, completely, really, quite, totally, very. Also check close cousins such as particularly, somewhat, extremely, highly, truly. List every hit with its line.
- By reader: for each hit, delete the word. If the meaning is unchanged, flag it. If it changes the meaning, do not flag.

Miss: "Their claim was totally unrealistic."
Fix: "Their claim was absurd." (or just "unrealistic")

Miss: "It is particularly difficult to reconcile the somewhat differing views expressed by the management team."
Fix: "It is difficult to reconcile the differing views expressed by the management team."

### R5. Doublets and triplets are reduced to one word

Why: writers repeat one concept in different words. The repeat adds length and no meaning.

Verify:
- By script: search for pairs and triples joined by "and" or "or" that are near-synonyms. Common ones: due and payable, cease and desist, null and void, terms and conditions (check), each and every, any and all, full and complete, true and correct, final and binding, knowledge and information, first and foremost, various and sundry, aid and abet.
- By reader: for each "X and Y" pair in the document, ask whether Y adds anything X does not. If not, flag it and propose the single word. Where the pair is a defined legal term the document must keep, say so and do not flag.

Miss: "Payment is due and payable on receipt."
Fix: "Payment is due on receipt."

Miss: "Cease and desist."
Fix: "Stop."

Miss: "Knowledge and information" (where the two mean the same here).
Fix: "Either knowledge or information", or one word, as the meaning requires.

### R6. One term is used for one concept, from start to finish

Why: using different terms for the same thing makes the reader wonder whether two things are meant. Synonyms for variety lower clarity. Federal writers are communicating requirements and how-to information, not creating literature.

Verify:
- By script: from your first read, build a list of the document's key terms (groups of people, documents, systems, steps, amounts). For each, search for likely alternates (for example "senior citizens" against "the elderly", "older adults", "seniors"; "form" against "application", "paperwork"; "user" against "customer", "client"). List each term with its alternates and where each appears.
- By reader: for each group with more than one term, decide whether they refer to the same thing. If yes, flag every use of the non-dominant term and propose the dominant one. If they refer to different things, do not flag, but if the document does not make the difference clear, say so.

Miss: A document that says "senior citizens" in the introduction and "the elderly" two paragraphs later for the same group.
Fix: use "senior citizens" in both places.

## Report format

For each finding, one entry:

- Rule: R1 to R6
- Where: section or heading, and line or paragraph
- Quote: the exact words
- Problem: one short sentence
- Fix: the suggested replacement, or "delete"

Group entries by rule, in order R1 to R6. End with a one-line count per rule (for example "R4: 5 findings"), and a list of any judgment calls you left unflagged and why. If the audience was not stated (R3), say so. Do not add praise, general advice, or findings that do not tie to one of the six rules.
