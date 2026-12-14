# Source: What to look for in a code review (Google's Engineering Practices documentation)

- URL: https://google.github.io/eng-practices/review/reviewer/looking-for.html
- Publisher: Google
- Licence: Creative Commons Attribution 3.0 (CC BY 3.0). The project home page (https://google.github.io/eng-practices/) says "The documents in this project are licensed under the CC-By 3.0 License". Credit: Google's Engineering Practices documentation, by Google.
- Retrieved: 13 December 2026, 9:02 PM US Eastern, by this repository's `fetch-sources` workflow
- SHA-256 of the fetched file: `5946a2fa713dbafed9a2846e187be7705e3f3240c2b925f13d45530791c0e4af`
- SHA-256 of the excerpt below, before rule numbers were added: `0d068ed480300d5e0e36a925c7b45a196ecb201dfa4e568eef2862d4e5e21967`
- Excerpt: four consecutive sections: Complexity, Tests, Naming, Comments; 474 words; 10 rules
- Changes: rule numbers R1 to R10 were added in bold at the start of the paragraphs that state a rule. No word of the text was changed. HTML headings, tables and example blocks were converted to Markdown.

---

## Complexity

**R1.** Is the CL more complex than it should be? Check this at every level of the CL—are individual lines too complex? Are functions too complex? Are classes too complex? “Too complex” usually means “can’t be understood quickly by code readers.” It can also mean “developers are likely to introduce bugs when they try to call or modify this code.”

**R2.** A particular type of complexity is over-engineering, where developers have made the code more generic than it needs to be, or added functionality that isn’t presently needed by the system. Reviewers should be especially vigilant about over-engineering. Encourage developers to solve the problem they know needs to be solved now, not the problem that the developer speculates might need to be solved in the future. The future problem should be solved once it arrives and you can see its actual shape and requirements in the physical universe.

## Tests

**R3.** Ask for unit, integration, or end-to-end tests as appropriate for the change. In general, tests should be added in the same CL as the production code unless the CL is handling an emergency.

**R4.** Make sure that the tests in the CL are correct, sensible, and useful. Tests do not test themselves, and we rarely write tests for our tests—a human must ensure that tests are valid.

**R5.** Will the tests actually fail when the code is broken? If the code changes beneath them, will they start producing false positives? Does each test make simple and useful assertions? Are the tests separated appropriately between different test methods?

**R6.** Remember that tests are also code that has to be maintained. Don’t accept complexity in tests just because they aren’t part of the main binary.

## Naming

**R7.** Did the developer pick good names for everything? A good name is long enough to fully communicate what the item is or does, without being so long that it becomes hard to read.

## Comments

**R8.** Did the developer write clear comments in understandable English? Are all of the comments actually necessary? Usually comments are useful when they explain why some code exists, and should not be explaining what some code is doing. If the code isn’t clear enough to explain itself, then the code should be made simpler. There are some exceptions (regular expressions and complex algorithms often benefit greatly from comments that explain what they’re doing, for example) but mostly comments are for information that the code itself can’t possibly contain, like the reasoning behind a decision.

**R9.** It can also be helpful to look at comments that were there before this CL. Maybe there is a TODO that can be removed now, a comment advising against this change being made, etc.

**R10.** Note that comments are different from documentation of classes, modules, or functions, which should instead express the purpose of a piece of code, how it should be used, and how it behaves when used.
