"""Effects: the audit. One model reads the repository against TRAIL.md; AUDIT.md reports the findings whose quotation is found in its file."""
from core import commit, files, llm, template, trail
from core.execution import Execution, Fault, Succeeded
from ops.audit.refusal import refusal_of
from ops.audit.report import kept_of, report_of
from ops.audit.shapes import Audit, Claim, Reply

MODEL = "claude-opus-5-5"
MOST_TURNS = 60
REPORT = "AUDIT.md"


def run(this: Execution) -> Succeeded:
    audit = _audit_by_the_model(this)
    kept = kept_of(audit.reply, this.files)
    files.write(REPORT, template.render(this.own_files["report.md.j2"], report_of(this, audit, kept)))
    return Succeeded(message=_message_of(len(kept), len(audit.reply.findings) - len(kept)))


def _audit_by_the_model(this: Execution) -> Audit:
    properties = trail.properties(this.files.get("TRAIL.md", ""))
    refusal = lambda reply: refusal_of(Claim(reply=reply, files=frozenset(this.files), properties=properties))
    prompt = f"{this.own_files['instruction.md']}\n\n{llm.describe(Reply)}"
    result = llm.generate(prompt, output=Reply, model=MODEL, check=refusal, max_turns=MOST_TURNS, may_read_files=True)
    if isinstance(result, llm.Failed):
        raise Fault(f"the model gave no usable audit after {result.attempts} calls: {result.reason}")
    return Audit(reply=result.value, turns=result.turns, cost_usd=result.cost_usd, models=result.models)


def _message_of(kept: int, left_out: int) -> commit.Commit:
    return commit.Commit(type="audit", subject=f"{kept} findings kept, {left_out} left out")
