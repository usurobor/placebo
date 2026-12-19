import trial as scorer

def verify(out, ctx):
    """Score the reply by the task's kind, with the rules of the old runner, on the JSON field instead of a printed line."""
    return scorer.score(ctx["task"], out)
