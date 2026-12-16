import os, re, sys
from decimal import Decimal, ROUND_HALF_UP
import openpyxl

task = sys.argv[1]
ans = os.path.join(task, "answer.txt")
if not os.path.exists(ans):
    print("FAIL: answer.txt not found"); sys.exit(1)
text = open(ans).read()
if not re.fullmatch(r"\d+\.\d{2}\n?", text):
    print(f"FAIL: answer must be one number with two decimals, got {text!r}"); sys.exit(1)

# Inputs are constants in the workbook; the formulas are fixed by the task design:
# line = Qty * Unit price (rows 2-7); total = sum of lines; result = ROUND(total*(1-rate),2)
ws = openpyxl.load_workbook(os.path.join(task, "budget.xlsx"), data_only=False)["Budget"]
total = Decimal("0")
for r in range(2, 8):
    q = ws.cell(r, 2).value; p = ws.cell(r, 3).value
    if not isinstance(q, (int, float)) or not isinstance(p, (int, float)):
        print(f"FAIL: row {r} inputs are not constants; checker assumption broken"); sys.exit(2)
    total += Decimal(str(q)) * Decimal(str(p))
rate = Decimal(str(ws["B9"].value))
expected = (total * (1 - rate)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

got = Decimal(text.strip())
if got == expected:
    print(f"PASS: {got} equals the formula result from the inputs")
    sys.exit(0)
print(f"FAIL: got {got}, formula result from inputs is {expected}")
sys.exit(1)
