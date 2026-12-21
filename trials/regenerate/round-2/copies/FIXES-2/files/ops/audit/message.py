"""The commit message of the run: how many findings were kept and left out, with the properties they name."""
from core.commit import Commit
from core.execution import Execution, Succeeded

from ops.audit.shapes import Audit


def get_succeeded(this: Execution, audit: Audit) -> Succeeded:
    return Succeeded(message=get_commit(this, audit))


def get_commit(this: Execution, audit: Audit) -> Commit:
    return Commit(type="audit", scope=this.name, subject=f"{len(audit.kept)} findings kept, {audit.left_out} left out",
                  trail=tuple(sorted({f.property for f in audit.kept if not f.proposed})),
                  new=tuple(sorted({f.property for f in audit.kept if f.proposed})))
