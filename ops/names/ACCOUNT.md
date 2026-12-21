# The names operation

One model reads the Python files of one folder and reports the names a cold reader would get wrong: a function, parameter, field, constant or file whose name, seen at one place where it is used, would lead a reader to say the wrong thing about what it is or does. For each: the file, the name, what a reader might take it for, a better name, and a quotation of one line that uses it.

The request's text is the folder to read, written from the repository's root, for example `core`.

A reply that names a file outside that folder, or a name that does not occur in the file it gives, is refused, so the model answers again. Each quotation is then looked for in its file, with runs of whitespace counted as one space. Findings whose quotation is found are reported in NAMES.md, by file; the others are counted as left out. The commit says how many were kept and how many left out.

Decisions that cost something: the model is `sonnet`; it may read files; it gets at most 60 turns.

The entry is `run(this)` in `ops/names/run.py`. Write the instruction for the model and the report's template beside it.
