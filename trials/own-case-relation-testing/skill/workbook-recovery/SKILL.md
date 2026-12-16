---
name: workbook-recovery
description: How to recover missing values in a workbook from the relations between its cells and sheets.
---

# Recovering missing values

## Method

1. For each missing cell, list every relation it could take part in: along its row, down its column, with the same item on another sheet, and through totals, averages, shares and changes over time.
2. Treat each relation as a hypothesis. Write it as a formula and test it on cells where every value is known. Keep a relation only if it reproduces those known cells.
3. When two relations could explain the same label, find known cells where the two give different numbers, and let those cells decide between them.
4. Fill a gap only from a relation that passed. Where a cell sits in two passed relations, compute it both ways. The two results must agree; a disagreement means a relation is wrong, so return to step 2.
5. Fill gaps in order of dependence. A recovered value that feeds another gap must satisfy that relation too.

## Before delivering

Test every kept relation once more on the completed workbook, including the cells you filled.
