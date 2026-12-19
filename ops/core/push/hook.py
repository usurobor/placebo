"""Effects: git's pre-push hook: only a push to main is checked. The rules over the push first, then the tests, then what the result decides."""
from ops.core.push.act import carry_out
from ops.core.push.gather import push_facts, tests_of
from ops.core.push.pure import PUSH_RULES, decide, main_update
from ops.core.push.shapes import Allow, Refuse
from ops.core.rules import check


def hook(stdin: str) -> int:
    if (update := main_update(stdin)) is None:
        return carry_out(Allow())
    push = push_facts(*update)
    bad = check(PUSH_RULES, push)
    return carry_out(Refuse(reasons=tuple(r.reason for r in bad)) if bad else decide(tests_of(push.sha)))
