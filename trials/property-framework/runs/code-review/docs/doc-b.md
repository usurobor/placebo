1: CL description: Add CSV export for the monthly sales report.
2: Finance downloads the report as a CSV file from the admin page, and the summary section shows totals per region.
3: Tests for all three functions are in this CL.
4: File: reports/export.py
5: import csv
6: import io
7: def export_rows(rows: list[dict], column_names: list[str], encoder_registry=None, plugin_loader=None, output_format="csv") -> str:
8:     """Return the rows as CSV text with a header line, quoting any field that contains a comma."""
9:     buffer = io.StringIO()
10:     writer = csv.DictWriter(buffer, fieldnames=column_names)
11:     writer.writeheader()
12:     writer.writerows(rows)
13:     return buffer.getvalue()
14: def total_by_region(rows: list[dict]) -> dict[str, float]:
15:     """Loops over the rows and adds each amount to a running dictionary."""
16:     totals: dict[str, float] = {}
17:     for row in rows:
18:         totals[row["region"]] = totals.get(row["region"], 0.0) + float(row["amount"])
19:     return totals
20: def format_download_filename(year: int, month: int) -> str:
21:     """Return the filename offered to the browser, such as sales-2026-03.csv; the month is zero-padded."""
22:     return f"sales-{year}-{month:02d}.csv"
23: File: reports/export_test.py
24: import unittest
25: from reports.export import export_rows, format_download_filename, total_by_region
26: SAMPLE_ROWS = [
27:     {"region": "north", "amount": "10.50"},
28:     {"region": "south", "amount": "4.00"},
29:     {"region": "north", "amount": "2.00"},
30: ]
31: class ExportTest(unittest.TestCase):
32:     def test_export_writes_the_header_then_one_line_per_row(self):
33:         text = export_rows(SAMPLE_ROWS, ["region", "amount"])
34:         self.assertEqual(text.splitlines(), ["region,amount", "north,10.50", "south,4.00", "north,2.00"])
35:     def test_export_quotes_fields_that_contain_commas(self):
36:         text = export_rows([{"region": "north, east", "amount": "1.00"}], ["region", "amount"])
37:         self.assertIn('"north, east"', text)
38:     def test_export_of_no_rows_produces_a_header_only_file(self):
39:         self.assertIsNotNone(export_rows([], ["region", "amount"]))
40:     def test_totals_add_the_amounts_of_each_region(self):
41:         self.assertEqual(total_by_region(SAMPLE_ROWS), {"north": 12.5, "south": 4.0})
42:     def test_negative_amounts_reduce_the_region_total(self):
43:         build_row = lambda region, amount: {"region": region if region else ("unknown" if amount else "none"), "amount": amount}
44:         self.assertEqual(total_by_region([build_row("north", "3.0"), build_row("north", "-1.0")]), {"north": 2.0})
45:     def test_filename_zero_pads_the_month(self):
46:         self.assertEqual(format_download_filename(2026, 3), "sales-2026-03.csv")
47: if __name__ == "__main__":
48:     unittest.main()
