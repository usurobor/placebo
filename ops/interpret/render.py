import json

def render(out, checked, meta):
    """The validated JSON, as the run folder's interpretation.json. tools/report.py is the only thing that writes markdown."""
    return {"files": {"interpretation.json": json.dumps(out, indent=1, ensure_ascii=False) + "\n"}, "message": ""}
