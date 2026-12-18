def render(out, checked, meta):
    return {"row": {"value": checked["value"], "reply": out["reason"], "turns": meta["turns"], "cost_usd": meta["cost"], "attempts": meta["attempts"]}}
