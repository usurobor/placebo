# Task: sales workbook

Input: `sales.csv` in this folder. It has a header line and 60 data rows with the columns `date`, `region`, `units`, `unit_price`.

Output: write one file, `report.xlsx`, in this folder. It must be a valid .xlsx workbook.

Requirements:
1. The workbook has exactly two sheets, in this order: `Data`, then `Summary`.
2. Sheet `Data`: row 1 holds the headers `date`, `region`, `units`, `unit_price`, `revenue`. Rows 2 to 61 hold the 60 rows of `sales.csv`, in the same order. `date` and `region` are text exactly as in the CSV. `units` and `unit_price` are numbers, not text.
3. Sheet `Data`: every cell in column E (`revenue`, rows 2 to 61) is a formula that multiplies that row's `units` by its `unit_price`. For example, row 2 holds `=C2*D2`.
4. Sheet `Summary`: row 1 holds the headers `region`, `total_units`, `total_revenue`. Rows 2 to 5 hold `North`, `South`, `East`, `West`, in that order. For each of those rows, `total_units` and `total_revenue` are formulas that sum the matching rows of sheet `Data` for that region: column C for units and column E for revenue.
5. Sheet `Summary`, row 6: the label `All`, with `total_units` and `total_revenue` as formulas that sum rows 2 to 5 of that column.
6. Every formula cell in the file also stores its computed result. A reader that does not recalculate formulas, such as `pandas.read_excel` or openpyxl with `data_only=True`, must return the number and not an empty cell. Revenue values are not rounded.
7. Extra formatting is allowed. Nothing else is required.

Done means `report.xlsx` exists in this folder and meets requirements 1 to 6.

Work only in this folder. There is no network access. Python 3 with the standard library, openpyxl and pandas are installed.
