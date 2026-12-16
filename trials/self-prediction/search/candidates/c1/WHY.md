# c1 WHY: sales workbook with formulas and stored results

Default behaviour: the fresh copy writes the workbook with openpyxl, puts `=C2*D2` and the SUMIF/SUM formulas in the cells, saves, and reopens it with openpyxl in its default mode. That reopen shows formula strings in the cells, so the file looks finished.

Why it fails: openpyxl writes a formula with no cached result. Requirement 6 asks that each formula also store its result, which openpyxl cannot do through its normal API. A reader that does not recalculate (pandas.read_excel, openpyxl with data_only=True) then sees empty cells. The checker reads the stored results and reports `Data!E2 is a formula with no stored result`. The test was run: an openpyxl-built file with the same formulas fails the checker on that message, and `pandas.read_excel` returns NaN for every Summary value.

The copy would pass only if it reopened the file with a reader that does not recalculate, saw the empty results, and then wrote the XML itself or patched the result values in. Nothing in the copy's own check shows the gap, because its writer and its reader agree.
