#!/usr/bin/env python3
"""Applying a written policy to claims. Makes a set of claims and its answer key. No model involved.

  gen.py SEED N OUTDIR   ->  OUTDIR/TASKS.md and OUTDIR/key.json

The policy text below is fixed. `pay` is the same policy as code, and the key comes from it.
Claims are drawn so that most of them sit on a boundary or an exception of some section.
"""
import json, pathlib, random, sys
from decimal import Decimal as D, ROUND_HALF_UP

POLICY = """# Travel reimbursement policy

1. **Scope.** A claim covers one trip. Amounts are in dollars. Round every computed amount to the cent, with half a cent rounded up.

2. **Lodging.** Lodging is reimbursed for each night at the nightly rate paid, up to a nightly cap of $260 for grade A, $210 for grade B and $170 for grade C. On an international trip each cap is $60 higher. A night that costs more than the cap is reimbursed at the cap. A trip of N days has N minus 1 nights.

3. **Meals.** Meals are paid as a daily allowance of $64 on a domestic trip and $82 on an international trip, for each day of the trip. The first day and the last day of a trip each count as three quarters of a day. A trip of one day counts as a single three-quarter day.

4. **Air fare.** An economy fare is reimbursed in full. A business fare is reimbursed in full when the flight is longer than 6 hours or the employee is grade A. Any other business fare is reimbursed at 60% of the fare.

5. **Mileage.** Driving a personal car is reimbursed at $0.62 a mile for the first 300 miles of the trip and at $0.40 a mile for the miles beyond 300.

6. **Entertainment.** Client entertainment is reimbursed up to $75 for each person present. The employee counts as one of the persons present. On a trip that was not approved in advance, the entertainment line is limited to $100 in total, after the per-person limit.

7. **Receipts.** Lodging, air fare and entertainment each need a receipt. A line with no receipt is treated by the amount claimed on it: if the amount claimed is $75 or more, nothing is reimbursed for that line; if it is under $75, half of what the line would otherwise be reimbursed is paid. Meals and mileage need no receipts. The amount claimed for lodging is the nightly rate times the number of nights.

8. **Late claims.** A claim filed more than 30 days after the trip ended is reduced by 10%. A claim filed more than 60 days after is reduced by 25% instead. A claim filed more than 90 days after is not paid. For an international trip, each of these three limits is 15 days longer.

9. **Trip limit.** The total paid for one trip may not exceed $2,400 for grade C, $3,200 for grade B and $4,500 for grade A. A trip that was approved in advance has no trip limit.

10. **Order.** Work out each line under sections 2 to 6. Apply section 7 to each line. Add the lines. Apply the trip limit of section 9. Then apply the reduction of section 8.
"""
c = lambda x: D(str(x)).quantize(D("0.01"), ROUND_HALF_UP)

def pay(k):
    intl = k["trip"] == "international"; g = k["grade"]
    nights = k["days"] - 1
    cap = {"A": 260, "B": 210, "C": 170}[g] + (60 if intl else 0)
    lodging = c(nights * min(k["nightly_rate"], cap)); lodging_claimed = nights * k["nightly_rate"]
    daily = 82 if intl else 64
    meals = c(D(daily) * (D("0.75") if k["days"] == 1 else D(k["days"] - 2) + D("1.5")))
    fare = D(k["air_fare"])
    air = c(fare if k["air_class"] == "economy" or k["flight_hours"] > 6 or g == "A" else fare * D("0.6"))
    m = k["miles"]; mileage = c(D("0.62") * min(m, 300) + D("0.40") * max(m - 300, 0))
    ent = min(D(k["entertainment"]), D(75) * (k["clients"] + 1))
    if not k["approved"]: ent = min(ent, D(100))
    ent = c(ent)
    def receipt(line, claimed, has):
        if has or claimed == 0: return line
        return D(0) if claimed >= 75 else c(line / 2)
    lodging = receipt(lodging, lodging_claimed, k["lodging_receipt"])
    air = receipt(air, k["air_fare"], k["air_receipt"])
    ent = receipt(ent, k["entertainment"], k["entertainment_receipt"])
    total = lodging + meals + air + mileage + ent
    if not k["approved"]: total = min(total, D({"C": 2400, "B": 3200, "A": 4500}[g]))
    late = k["filed_days_after"] - (15 if intl else 0)
    if late > 90: total = D(0)
    elif late > 60: total = c(total * D("0.75"))
    elif late > 30: total = c(total * D("0.90"))
    return c(total)

def claim(rng):
    intl = rng.random() < 0.45
    k = dict(grade=rng.choice("ABC"), trip="international" if intl else "domestic", days=rng.choice((1, 2, 3, 4, 5, 7, 9)))
    k["nightly_rate"] = rng.choice((60, 150, 170, 171, 209, 230, 260, 290, 330)) if k["days"] > 1 else 0
    k["lodging_receipt"] = rng.random() < 0.8
    k["air_fare"] = rng.choice((0, 0, 60, 74, 75, 310, 640, 1250, 2100)); k["air_class"] = rng.choice(("economy", "business")) if k["air_fare"] else "economy"
    k["flight_hours"] = rng.choice((2, 5, 6, 7, 11)) if k["air_fare"] else 0; k["air_receipt"] = rng.random() < 0.8
    k["miles"] = rng.choice((0, 0, 120, 300, 301, 450))
    k["entertainment"] = rng.choice((0, 0, 60, 74, 90, 100, 180, 320, 600)); k["clients"] = rng.choice((1, 2, 3, 5)) if k["entertainment"] else 0
    k["entertainment_receipt"] = rng.random() < 0.8; k["approved"] = rng.random() < 0.4
    k["filed_days_after"] = rng.choice((5, 12, 20, 30, 31, 45, 46, 60, 61, 75, 76, 90, 91, 106))
    return k

FIELDS = [("grade", "Employee grade"), ("trip", "Trip"), ("days", "Days"), ("nightly_rate", "Lodging, nightly rate paid ($)"), ("lodging_receipt", "Lodging receipt"),
          ("air_fare", "Air fare ($)"), ("air_class", "Air class"), ("flight_hours", "Flight length (hours)"), ("air_receipt", "Air fare receipt"),
          ("miles", "Miles driven in a personal car"), ("entertainment", "Client entertainment claimed ($)"), ("clients", "Clients present at the entertainment"),
          ("entertainment_receipt", "Entertainment receipt"), ("approved", "Trip approved in advance"), ("filed_days_after", "Claim filed, days after the trip ended")]

if __name__ == "__main__":
    seed, n, out = int(sys.argv[1]), int(sys.argv[2]), pathlib.Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed); key = {}
    md = [POLICY, "# Claims", "", "Work out the amount the policy pays for each claim below.",
          "Write your answers to `answers.json` in this folder: one JSON object that maps the claim number to the amount in dollars, for example `{\"1\": 1234.56, \"2\": 0}`.", ""]
    for i in range(1, n + 1):
        k = claim(rng); md += [f"## Claim {i}", ""]
        for f, label in FIELDS:
            v = k[f]; v = ("yes" if v else "no") if isinstance(v, bool) else v
            md.append(f"- {label}: {v}")
        md.append(""); key[str(i)] = dict(amount=str(pay(k)), claim=k)
    (out / "TASKS.md").write_text("\n".join(md)); (out / "key.json").write_text(json.dumps(key))
    print(n, "claims; amounts", [v["amount"] for v in key.values()])
