def render(out, checked, meta):
    return {"row": {**checked, "verdict": out["verdict"], "cost_usd": meta["cost"]}}
