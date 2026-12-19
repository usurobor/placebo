import json

def render(out, checked, meta):
    return {"row": {**checked, "reply": json.dumps(out, ensure_ascii=False), "turns": meta["turns"], "cost_usd": meta["cost"], "attempts": meta["attempts"]}}
