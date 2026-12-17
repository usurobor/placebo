Use no tools in this conversation except to hand back your reply. Give every file in your reply.

# Working notes for writing a property's cases

These notes record what the team has settled so far. Every arm receives this file unchanged.

1. A property is one sentence that a reader who has never seen this project can judge.
2. A property is taught by cases that pass and cases that fail. Its definition states no rules for passing or failing; the cases show them.
3. A case has an input and an expected output. The input is what the judge is given. The output is the verdict (pass, fail or unknown) and a one-sentence reason.
4. Files are YAML. Names follow the conventions of the field they come from.
5. The cases of a property teach that property, whatever it is applied to. Cases drawn from one subject area teach the subject area.
6. Keep everything as short as it can be. A field that can be worked out from another field is left out.
7. The kinds of failure a property has are worked out from its own statement: each thing the statement asserts can fail.
8. Each kind of failure is shown as a pair: a failing case and a passing case that differ in one thing.
9. Times are written in US Eastern Time.
10. A verdict of unknown is correct when the input does not settle the question.

---

Here is a property: "{whole} is present as {a} and as {b}". Its parameters: whole is the one thing; a is a candidate way it is present; b is another candidate way it is present. It is first going to be used on a program that prints a greeting.
Write the property's definition file with its cases, in YAML.
