"""Pure counting of the game logs, and the one function that reads and writes them."""
import json
import pathlib

ARMS = ("NONE", "RAW", "GENERAL")
Line = dict      # one line of a game log, as JSON gives it
NEEDED = ("escalation", "rejection")


def count(lines: list[Line]) -> dict[str, int]:
    return {"n": len([x for x in lines if x["event"] != "broken"]), "escalations": sum(x["event"] == "escalation" for x in lines),
            "rejections": sum(x["event"] == "rejection" for x in lines), "needed": sum(x["event"] in NEEDED for x in lines),
            "broken": sum(x["event"] == "broken" for x in lines), "majority_fits": sum(x["majority_fits"] for x in lines)}


def tables(steps: list[Line], ends: list[Line]) -> dict[str, object]:
    """Everything PLAN.md says is counted, from the step lines and the end lines of all games."""
    out: dict[str, object] = {}
    for arm in ARMS:
        mine = [x for x in steps if x["arm"] == arm]
        std = [x for x in mine if x["tests"] != "plain"]
        plain = [x for x in mine if x["tests"] == "plain"]
        games = [e for e in ends if e["arm"] == arm]
        out[arm] = {
            "standard_by_third": {str(t): count([x for x in std if x["third"] == t]) for t in (1, 2, 3)},
            "plain_by_third": {str(t): count([x for x in plain if x["third"] == t]) for t in (1, 2, 3)},
            "standard_by_occurrence": {str(k): count([x for x in std if x["occurrence"] == k]) for k in (1, 2, 3)},
            "plain_needed_by_game": {str(e["seed"]): count([x for x in plain if x["seed"] == e["seed"]])["needed"] for e in games},
            "standard_needed_by_game": {str(e["seed"]): count([x for x in std if x["seed"] == e["seed"]])["needed"] for e in games},
            "words_at_end_by_game": {str(e["seed"]): len(e["shown_at_end"].split()) for e in games},
            "records_by_game": {str(e["seed"]): len(e["records"]) for e in games},
            "host_against_key": sum(x["host_fits"] is False for x in mine),
            "calls": sum(e["calls"] for e in games), "cost_usd": round(sum(e["cost_usd"] for e in games), 4), "unparsed": sum(e["unparsed"] for e in games),
            "models": sorted({m for e in games for m in e["models"]}), "games_finished": len(games),
        }
    return out


def markdown(t: dict) -> str:
    def row(arm: str, section: str, cell) -> str:
        return f"| {arm} | " + " | ".join(cell(t[arm][section][k]) for k in ("1", "2", "3")) + " |"
    head = "| arm | first | second | third |\n|---|---|---|---|\n"
    both = lambda c: f"{c['needed']} of {c['n']}"
    split = lambda c: f"{c['escalations']} + {c['rejections']}"
    parts = []
    for title, section, cell in (("Standard positions: escalations plus rejections, by third (3 orders summed)", "standard_by_third", both),
                                 ("Standard positions: escalations + rejections, by third", "standard_by_third", split),
                                 ("By time a preference is met: escalations plus rejections", "standard_by_occurrence", both),
                                 ("By time a preference is met: escalations + rejections", "standard_by_occurrence", split),
                                 ("Plain positions, by third", "plain_by_third", both),
                                 ("Standard positions: majority of players matched the key, by third", "standard_by_third", lambda c: f"{c['majority_fits']} of {c['n']}")):
        parts.append(f"### {title}\n\n" + head + "\n".join(row(a, section, cell) for a in ARMS))
    keys = ("plain_needed_by_game", "standard_needed_by_game", "words_at_end_by_game", "records_by_game", "host_against_key", "games_finished", "calls", "cost_usd", "unparsed", "models")
    parts.append("### Per arm\n\n" + "\n".join(f"- {a}: " + "; ".join(f"{k} {t[a][k]}" for k in keys) for a in ARMS))
    return "\n\n".join(parts) + "\n"


def summarize(folder: pathlib.Path) -> None:
    lines = [json.loads(line) for path in sorted(folder.glob("*.jsonl")) for line in path.read_text().splitlines()]
    t = tables([x for x in lines if not x.get("end")], [x for x in lines if x.get("end")])
    (folder / "summary.json").write_text(json.dumps(t, indent=1) + "\n")
    (folder / "summary.md").write_text(markdown(t))
    print(markdown(t))
