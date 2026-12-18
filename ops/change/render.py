def render(out, checked, meta):
    msg = out["reason"].strip() + "\n\n" + "".join(f"Trail: {p}\n" for p in out["properties"])
    return {"files": checked["files"], "message": msg}
