def render(out, checked, meta):
    return {"files": checked["files"], "message": f"Test that fails for a failure: {', '.join(checked['failing'])}\n\n{out['reason'].strip()}\n"}
