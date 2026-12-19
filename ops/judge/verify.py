def verify(out, ctx):
    """The task counts as right only on PASS. Anything else is wrong."""
    return {"right": isinstance(out, dict) and out.get("verdict") == "PASS"}
