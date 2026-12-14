# Seeded lines

- doc-a, line 3, R3: the CL defers tests for the email sending and nightly entry point to a later CL although this is routine work, not an emergency.
- doc-a, line 11, R7: the constant `LIMIT` is used as the SMTP timeout but its name does not say what is limited or in what unit.
- doc-a, line 43, R9: a pre-existing TODO about emailing purchasing is left in place although this CL implements exactly that.
- doc-a, line 48, R1: one comprehension condition mixes `or` and `and` without parentheses plus a lookup and a startswith call, so its meaning is easy to misread and to break.
- doc-b, line 16, R10: the docstring describes how the function works (single pass, dict accumulator) rather than its purpose, use or behaviour.
- doc-b, line 21, R2: the filename function takes prefix and extension parameters that nothing needs; only sales-...csv names are required now.
- doc-b, line 38, R5: the test named for comma quoting only asserts that "east" appears, so it still passes if quoting is broken.
- doc-b, line 47, R6: the expected value is built with a dict comprehension holding a conditional, adding logic to a test.
- doc-b, line 53, R4: the three amounts sum to 4.0, not 4.25, so the test is wrong.
- doc-c, line 17, R1: one return line nests a conditional expression, a generator and a second conditional expression, too complex to read quickly.
- doc-c, line 18, R9: a pre-existing comment advises against showing amounts on the slip, yet this CL adds exactly that and the comment was not removed.
- doc-c, line 35, R4: 27 February to 2 March 2026 is 3 days overdue (February has 28 days), but the test expects 4.
- doc-c, line 46, R7: the test method is named `test_fine_is_correct`, which does not say what scenario it checks.
