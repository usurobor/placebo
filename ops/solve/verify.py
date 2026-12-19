import trial as scorer

def verify(out, ctx):
    """Run the existing scorer on the answer: the number must read back from a `COUNT:` line and lie in the task's range."""
    value = scorer.read_number(ctx["task"], f"COUNT: {out['count']}")
    if value is None:
        raise ValueError(f"count {out['count']} is outside the range of task {ctx['task']['id']}")
    return {"value": value}
