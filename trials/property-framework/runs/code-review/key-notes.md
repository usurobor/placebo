# Seeded lines

- doc-a, line 3, R3: the CL defers its tests to a follow-up CL although it is routine work, not an emergency.
- doc-a, line 34, R8: the comment restates what the next loop does instead of explaining why.
- doc-a, line 44, R9: a pre-existing TODO about notifying purchasing is left in place although this CL implements exactly that.
- doc-a, line 46, R7: the entry-point function is named `go`, which does not communicate what it does.
- doc-a, line 48, R1: one line packs several nested conditions, a generator and a lookup into a single list comprehension that cannot be understood quickly.
- doc-b, line 7, R2: the export function takes an encoder registry, plugin loader and output format that nothing uses; only CSV is needed now.
- doc-b, line 15, R10: the docstring describes the implementation (looping and a running dictionary) rather than the function's purpose, use or behaviour.
- doc-b, line 39, R5: the assertion `assertIsNotNone` on a string-returning function will pass even when the function is broken.
- doc-b, line 43, R6: the test builds its rows with a lambda holding nested conditionals, adding needless complexity to a test.
- doc-c, line 12, R9: a pre-existing comment advises against charging fines in this code, yet this CL adds exactly that, so it should have been removed or reconsidered.
- doc-c, line 21, R1: a single return line nests two conditional expressions, a generator count and an all() check, which is too complex to read quickly.
- doc-c, line 27, R7: the test class is named `Test1`, which says nothing about what it tests.
- doc-c, line 33, R4: the test expects a 1.50 fine for four overdue days at 25 cents, but the correct value is 1.00, so the test is wrong.
