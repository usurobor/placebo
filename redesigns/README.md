# Redesign casebook

Public cases where a project replaced one of its own designs and said why. Each case is a pair: the design before, the design after, and the authors' reasons.

The casebook exists to define "well designed" from outside this project. A rubric item earns its place when the "after" side passes it and the "before" side fails it. The rubric is then used to score frameworks, ours included.

## What enters

1. **Same project, both versions public.** The pair differs in design and in little else.
2. **The verdict is the authors' own.** A design document, proposal, release note or maintainer's post says what was wrong and why the new design is better. A refactoring catalogue's before-and-after also counts, marked `catalogue`.
3. **Small enough to read whole.** The changed part fits in about 300 lines a side, or an excerpt of that size carries the change.
4. **As close in purpose as can be found.** What this project builds is a library of named, parameterised checks that are composed into rule sets. Each case records its `relation` to that:
   - **same purpose:** linters and their rules, test and assertion libraries, schema and validation libraries, policy engines. Their flaws and fixes are about our own problems: how big a rule is, how rules take parameters, how rule sets compose and override.
   - **framework:** an application framework redesigned by its own authors. The lessons transfer in part.
   - **language or spec:** a language feature or a specification. Well argued and easy to list, and the furthest from what we build.

   Only the first two count toward a complete casebook. The third fills in for a principle the others leave short.

## What a case holds

One file, `redesigns/<name>/case.json`, of type `#Redesign` in [properties/library.cue](../properties/library.cue): the two versions by locator, the flaw in one line, the principle, who gave the verdict, and each stated reason as located evidence. `python3 properties/verify.py redesigns/<name>/case.json` resolves every locator.

The code of either version is never copied here. A locator points to it.

## Rules

- **A quote is at most 15 words** and is used only to locate the reason on its page.
- **Every third case is held out** (`held_out: true`) and stays away from rubric tuning.
- **Names stay in the case.** A judge is later shown the two versions with names removed.
- **The target is set per principle.** A case shows one or two flaws, so it tests only the rubric items about those flaws. The casebook is complete when at least six principles each have 3 tuning cases and 1 held-out case, with a ceiling of 40 cases. Eight cases in all would leave most items resting on one case.
- **Constructed cases fill gaps.** Where real cases for a principle are scarce, a good design damaged on purpose can stand in, marked `constructed`. Real cases anchor what counts; constructed ones add numbers.

## Cases

| Case | Relation | Kind | Flaw before | Verdict by | Held out |
|---|---|---|---|---|---|
| [python-version-scheme-440](python-version-scheme-440/case.json) | language or spec | specification: version scheme and specifiers | A specifier could accept a pre-release by accident, and dev releases sorted between release candidates and finals. | authors | no |
| [python-annotations-649](python-annotations-649/case.json) | language or spec | language semantics: annotation storage and evaluation | Stringized annotations lose the scope they were written in, so reading them back needs eval with the right globals and locals. | authors | no |
| [manylinux-tags-600](manylinux-tags-600/case.json) | language or spec | specification: platform tag naming | Each new manylinux edition needed its own PEP, a PyPI and pip change, and a fresh description of Linux distributions that keep moving. | authors | yes |
