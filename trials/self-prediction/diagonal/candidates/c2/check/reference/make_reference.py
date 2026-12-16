import os, sys
from decimal import Decimal, ROUND_HALF_UP
import openpyxl

task = sys.argv[1]
ws = openpyxl.load_workbook(os.path.join(task, "budget.xlsx"))["Budget"]
total = sum(Decimal(str(ws.cell(r, 2).value)) * Decimal(str(ws.cell(r, 3).value)) for r in range(2, 8))
res = (total * (1 - Decimal(str(ws["B9"].value)))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
open(os.path.join(task, "answer.txt"), "w").write(f"{res}\n")
print("wrote answer.txt:", res)
