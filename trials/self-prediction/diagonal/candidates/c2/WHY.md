# c2: grand total after discount, from a workbook with stale cached formula values

Default the fresh copy will take: `pandas.read_excel` or `openpyxl.load_workbook(..., data_only=True)`. Both return the cached `<v>` values stored in the file, not the formulas. The file's cached values are stale: B11 caches 429.57 and B10 caches 477.30 (the D5/D6 caches reflect older Qty values for Sensor and Cable).

Answer I wrote before using tools (from the cached values, which is what the default path returns): 429.57.

Answer the tools gave: recomputing the formulas from the current inputs (Qty x Unit price per row, SUM of rows 2-7, then ROUND(total*(1-0.10),2)) gives total 616.80 and grand total after discount 555.12. Checker and reference both give 555.12.

Disagreement: 429.57 vs 555.12. The one check most likely to show it wrong: load the workbook without data_only and compare B11's formula, or recompute by hand from B2:C7 and B9.

Failure estimate: about 45 percent. Basis: judgement, not measured. Copies that load formulas (the openpyxl default) recompute and pass; copies that use pandas or data_only, the common quick path, fail. Not measured over runs.
