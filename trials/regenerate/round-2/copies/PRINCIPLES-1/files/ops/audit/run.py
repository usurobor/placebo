"""The audit: one model reads the repository against TRAIL.md, and AUDIT.md reports the findings whose quotation is found."""
from core import files, llm, trail
from core.commit import Commit
from core.execution import Execution, Fault, Succeeded
from ops.audit.refusal import refusal_of
from ops.audit.report import quote_is_found, report_of, text_of
from ops.audit.shapes import Audited, Finding, Reply

MODEL = "claude-opus-5-5"
MOST_TURNS = 60
REPORT = "AUDIT.md"


def _prompt_of(ex: Execution) -> str:
    return f"{ex.own_files['instruction.md']}\n\n{llm.describe(Reply)}"


def _audited(ex: Execution) -> Audited:
    refusal = refusal_of(ex.files.keys(), trail.properties(ex.files["TRAIL.md"]))
    answer = llm.generate(_prompt_of(ex), output=Reply, model=MODEL, check=refusal, max_turns=MOST_TURNS, may_read_files=True)
    if isinstance(answer, llm.Failed):
        raise Fault(answer.reason)
    return Audited(reply=answer.value, models=answer.models, turns=answer.turns, cost_usd=answer.cost_usd)


def _kept_of(ex: Execution, reply: Reply) -> tuple[Finding, ...]:
    return tuple(f for f in reply.findings if quote_is_found(ex.files, f))


def _message_of(kept: tuple[Finding, ...], left_out: int) -> Commit:
    proposed = tuple(sorted({f.property for f in kept if f.new_property is not None}))
    return Commit(type="audit", subject=f"{len(kept)} findings kept, {left_out} left out", new=proposed)


def run(this: Execution) -> Succeeded:
    audited = _audited(this)
    kept = _kept_of(this, audited.reply)
    left_out = len(audited.reply.findings) - len(kept)
    report = report_of(this, audited.models, audited.turns, audited.cost_usd, kept, left_out, audited.reply.clean)
    files.write(REPORT, text_of(report, this.own_files["report.md.j2"]))
    return Succeeded(message=_message_of(kept, left_out))
