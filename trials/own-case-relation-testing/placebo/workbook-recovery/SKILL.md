---
name: workbook-recovery
description: How to handle a workbook while recovering missing values in its cells and sheets.
---

# Recovering missing values

## Method

1. For each sheet, note its name, its position in the workbook and the range that holds data, and keep the sheets in the order in which the workbook presents them.
2. Treat each cell as part of a table. Keep the header row and the label column as they are and write only into cells that hold a marker. Leave the cells around them untouched.
3. When two sheets use the same label, keep the spelling and the capital letters of each sheet as you found them, and leave both labels in place.
4. Write a value as a number and never as text. Where a column shows decimals, write the value in the style of that column. Keep the number format of the cell and the width of the column.
5. Save the result under the file name the task asks for. A workbook that is saved keeps every sheet it had when it was opened.

## Before delivering

Open the saved workbook once more and confirm that it loads, including the sheets you did not change.
