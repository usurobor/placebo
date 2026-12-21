# The audit

Purpose: one model reads the repository against TRAIL.md and reports findings, each with a quotation; the script checks quotations and writes AUDIT.md.

Modules: `__init__` (TRAIL = "TRAIL.md", MODEL = "sonnet"), `run`, `ask`, `findings`, `report`. `findings` and `report` pure.

`run` steps, in order: `ask_the_model(this) -> Reply` (raises Fault(asked.reason) on llm.Failed); `get_findings(reply.value, this.files)`; `render_report(findings, reply, this) -> str` (template.render(this.own_files[TEMPLATE], report_data(findings, reply, this))); `update_audit_file(report)` (files.write(REPORT, report)); return Succeeded(message=commit_message(findings)).

`ask`: INSTRUCTION = "instruction.md", MAX_TURNS = 110. `ask_for_findings(this) -> Reply | llm.Failed` calls llm.generate(prompt, output=AuditOutput, model=MODEL, may_read_files=True, max_turns=MAX_TURNS, check=reason_refused over this.files). `prompt(this)` joins with "\n\n": instruction text stripped; llm.describe(AuditOutput, AuditOutput.example()); "## TRAIL.md\n\n" + stripped TRAIL.md text of this.files (empty if absent).

`findings`: Finding(file, property, sentence, quote, quote_file: Text; new_property: Text | None = None). AuditOutput(findings: tuple[Finding,...], clean: tuple[str,...]) with classmethod example(): one Finding(file="README.md", property="linked", sentence="The figure 85% is linked to reports that do not contain it.", quote="85% of runs", quote_file="FINDINGS.md"), clean=("GLOSSARY.md",). CheckedFinding(Finding) adds quote_found: bool. Reply is a Protocol: value: AuditOutput, turns: int | None, cost_usd: float | None.
`file_text(files, path)`: normpath the path (posixpath); None if it starts "/" or is ".." or starts "../"; else files.get. `collapse_whitespace`: runs of whitespace → one space, stripped. `quotation_is_in_file`: file_text of quote_file exists and collapsed quote is a substring of collapsed text. `get_findings` keeps order, adds quote_found.
`reason_refused(out, files) -> str | None`; known = trail.properties(TRAIL text). Scan findings in order, first failing rule returns:
1. file_text(f.file) is None: "file {f.file!r} is not a file of the repository, written from its root"
2. new_property set and (≠ property or in known): "new_property {…!r} must equal property {…!r} and not be a row of TRAIL.md"
3. new_property None and property not in known: "property {…!r} is not a row of TRAIL.md and is not declared in new_property"
Then each clean name: unreadable: "clean file {name!r} is not a file of the repository, written from its root"; normpath equals a finding's normpath file: "clean file {name!r} also has a finding".

`report`: REPORT = "AUDIT.md", TEMPLATE = "report.md.j2". Shapes ShownFinding(sentence, property, proposed, quote_file, quote), FileFindings(file, findings), ReportData(when, commit, model, turns, cost: str; kept, left_out: int; by_file; clean). Functions: kept_of (quote_found only), left_out_of (count), turns_shown ("unknown" if None else str), cost_shown ("unknown" if None else "$" + four decimals), grouped_by_file (kept only, files in first-appearance order, findings in order), shown (collapse whitespace, then escape_links on sentence and quote; proposed = bool(new_property)), escape_links ("](" → "]\(" ), report_data. when = this.started.strftime("%d %b %Y, %H:%M ET"); commit = this.head; model = MODEL; clean = reply.value.clean unfiltered.
`commit_message(findings) -> Commit(type="audit", subject=f"{kept} findings, {left_out} left out, against TRAIL.md", trail=…, new=…)`: counts over all/kept; trail = sorted distinct property of kept findings without new_property; new = sorted distinct new_property of kept; both tuples.

Write the Python files of the operation in `ops/audit/`: `__init__.py`, `run.py`, `ask.py`, `findings.py`, `report.py`. The two text files in that folder are given and must not be changed. You may read `core/`, `base/` and `infra/` to use them correctly, and you may not change them. Write complete files. When you are done, stop.
