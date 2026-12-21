# The audit

One model reads the repository against the properties in TRAIL.md and reports findings: for each, the file, the property it breaks, one sentence, and a quotation with the file it is quoted from. It may propose a property that is not yet in TRAIL.md, and it names the files it found fine.

A reply that names a file or a property that does not exist is refused, so the model answers again. Each quotation is then looked for in its file. Findings whose quotation is found are reported in AUDIT.md, by file; the others are counted as left out. The commit says how many were kept and how many left out.

The operation's entry is `run(this)` in `ops/audit/run.py`. The instruction for the model and the report's template are given beside it.
