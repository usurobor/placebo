# Audit

Run 20 Dec 2026, 16:26 ET on commit `43bd536` by one fresh copy of `sonnet` with read-only tools, from its own instruction file. Turns: 49. Cost: $0.8907. Findings: 11 whose quotation was found in the file named, 0 left out because it was not.

Each run replaces this file; earlier audits are in its history. This file is written by a script from the model's answer, which is kept in the run's record.

## `FINDINGS.md`

- FINDINGS.md says the researchers sentence gave 3.7 against 4.1 through the runner's form, a difference of −1.7 (−2.2 to −1.2), but the answer-form results give −0.4 (−0.9 to +0.1), no clear difference; −1.7 is the free-text figure.
  - Property: **linked**
  - Evidence, in `trials/answer-form/runs/2026-12-19-1947/RESULTS.md`: "Difference -0.4 (95% interval -0.9 to +0.1): no clear difference."
- FINDINGS.md and README.md say the form weakens the researchers effect by about half, while ARCHITECTURE.md (and trials/README.md and INBOX.md) say the same trial showed it weakened about fourfold (−1.7 in free text against −0.4 through the form).
  - Property: **consistent**
  - Evidence, in `ARCHITECTURE.md`: "asking for the answer through a form weakened the effect under study about fourfold"
- FINDINGS.md concludes that a form always weakens an effect of this kind and that every earlier result through the runner's form should be halved, which goes beyond one trial on one model and one question, with free text and form versions that differ in more than the form, and the envelope report found the step's form did not weaken the effect.
  - Property: **measured**
  - Evidence, in `trials/envelope/REPORT.md`: "The step's format did not weaken the effect, as predicted; if anything it showed the biggest gap."
- FINDINGS.md lists unrelated names under 'Did not help' (5.53, 5.55) and cites the 19 December rerun only for the researchers, leaving out that the rerun showed unrelated names alone lowered the guess clearly (5.0 to 4.2).
  - Property: **complete**
  - Evidence, in `trials/prime/runs/2026-12-19-1201/RESULTS.md`: "Any added sentence seemed to shift the answers, even one naming unrelated scientists"
- FINDINGS.md and README.md call pattern 1 'too gloomy about tasks it can do' and pool 18 'never wrong' sizes, but four of those sizes were ones where every run abstained, so for them the model did not do the task and the pool is not all tasks it can do.
  - Property: **complete**
  - Evidence, in `trials/forecast-sweep/REPORT.md`: "Never wrong, all abstained (4 sizes):"
- FINDINGS.md lists the track-record sentence as the fix that helped (79 to 31), but forecast-record has no placebo arm of the same shape, which CRITERIA.md requires of a fix.
  - Property: **controlled**
  - Evidence, in `CRITERIA.md`: "It reduces the failure against nothing added, and against a placebo of the same shape."
- FINDINGS.md calls the care sentence a 'placebo' that cut padding from 2.70 to 1.60, but GLOSSARY.md defines a placebo as text without the content, and the quota report describes this sentence as one that asks for care and so has an effect.
  - Property: **consistent**
  - Evidence, in `GLOSSARY.md`: "**placebo** | Text of the same length and shape as the text under test, without its content"

## `README.md`

- README.md says the answer-form trial used 20 copies a version, but the run used 40 per version (FINDINGS.md says 40 too), and the form result is a nonsignificant −0.4 against −1.7 in free text, so 'about half as much' is not what the run shows.
  - Property: **checked**
  - Evidence, in `trials/answer-form/runs/2026-12-19-1947/RESULTS.md`: "40 fresh copies of haiku (claude-haiku-5-5) per version answered each question once"
- README.md tells a newcomer to add a line to ops/audit/REQUEST.md to ask for an audit, but that file does not exist in ops/audit and a request is now a file under ops/audit/requests/.
  - Property: **current**
  - Evidence, in `ARCHITECTURE.md`: "A request is one tracked file, `ops/<name>/requests/<any-name>.md`, and its whole text is the request."
- README.md says a refused push is tried three times before the run gives up, but ARCHITECTURE.md's state table says a push refused twice ends in PUSH_REFUSED and is not tried a third time.
  - Property: **consistent**
  - Evidence, in `ARCHITECTURE.md`: "nothing: the push is not tried a third time"

## `trials/README.md`

- trials/README.md dates the quota run 19 Dec 2026, but the run folder it reports from is 2026-12-18-1917, an ET timestamp on 18 December (the envelope row has the same problem).
  - Property: **consistent**
  - Evidence, in `trials/quota/REPORT.md`: "runs/2026-12-18-1917/RESULTS.md"

## Nothing wrong

`GLOSSARY.md`, `CONVENTIONS.md`, `CRITERIA.md`, `BACKLOG.md`, `ops/audit/instruction.md`, `ops/trial/interpret/instruction.md`, `ops/trial/judge/instruction.md`, `ops/trial/solve/instruction.md`, `ops/eng/design/instruction.md`, `ops/eng/code/instruction.md`, `ops/eng/test/instruction.md`
