"""The commit message of an audit."""
from core.commit import Commit
from ops.audit.shapes import Checked


def get_message(checked: Checked) -> Commit:
    proposed = sorted({f.new_property for f in checked.kept if f.new_property is not None})
    return Commit(type="audit", subject=f"{len(checked.kept)} findings kept, {checked.left_out} left out", new=tuple(proposed))
