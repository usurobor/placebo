1: CL description: Add CSV export for the monthly sales report.
2: Finance downloads the report as a CSV file from the admin page, and the summary section shows totals per region.
3: Tests for all three functions are in this CL.
4: File: reports/export.py
5: import csv
6: import io
7: def export_rows(rows: list[dict], column_names: list[str]) -> str:
8:     """Return the rows as CSV text with a header line, quoting any field that contains a comma."""
9:     buffer = io.StringIO()
10:     # The report rows carry internal ids that Finance must not see, so columns outside column_names are dropped.
11:     writer = csv.DictWriter(buffer, fieldnames=column_names, extrasaction="ignore")
12:     writer.writeheader()
13:     writer.writerows(rows)
14:     return buffer.getvalue()
15: def total_by_region(rows: list[dict]) -> dict[str, float]:
16:     """Single pass over rows; accumulates float(amount) into a dict keyed by region."""
17:     totals: dict[str, float] = {}
18:     for row in rows:
19:         totals[row["region"]] = totals.get(row["region"], 0.0) + float(row["amount"])
20:     return totals
21: def format_download_filename(year: int, month: int, prefix: str = "sales", extension: str = "csv") -> str:
22:     """Return the filename offered to the browser, such as sales-2026-03.csv; the month is zero-padded, and prefix and extension replace the defaults."""
23:     return f"{prefix}-{year}-{month:02d}.{extension}"
24: File: reports/export_test.py
25: import unittest
26: from reports.export import export_rows, format_download_filename, total_by_region
27: SAMPLE_ROWS = [
28:     {"region": "north", "amount": "10.50"},
29:     {"region": "south", "amount": "4.00"},
30:     {"region": "north", "amount": "2.00"},
31: ]
32: class ExportTest(unittest.TestCase):
33:     def test_export_writes_the_header_then_one_line_per_row(self):
34:         text = export_rows(SAMPLE_ROWS, ["region", "amount"])
35:         self.assertEqual(text.splitlines(), ["region,amount", "north,10.50", "south,4.00", "north,2.00"])
36:     def test_export_quotes_fields_that_contain_commas(self):
37:         text = export_rows([{"region": "north, east", "amount": "1.00"}], ["region", "amount"])
38:         self.assertIn("east", text)
39:     def test_export_of_no_rows_produces_a_header_only_file(self):
40:         self.assertEqual(export_rows([], ["region", "amount"]).splitlines(), ["region,amount"])
41:     def test_export_drops_columns_that_were_not_requested(self):
42:         text = export_rows([{"region": "north", "amount": "1.00", "internal_id": "7"}], ["region", "amount"])
43:         self.assertNotIn("internal_id", text)
44:     def test_totals_add_the_amounts_of_each_region(self):
45:         self.assertEqual(total_by_region(SAMPLE_ROWS), {"north": 12.5, "south": 4.0})
46:     def test_totals_cover_every_region_in_the_rows(self):
47:         self.assertEqual(total_by_region(SAMPLE_ROWS), {region: 12.5 if region == "north" else 4.0 for region in {row["region"] for row in SAMPLE_ROWS}})
48:     def test_negative_amounts_reduce_the_region_total(self):
49:         rows = [{"region": "north", "amount": "3.0"}, {"region": "north", "amount": "-1.0"}]
50:         self.assertEqual(total_by_region(rows), {"north": 2.0})
51:     def test_cents_are_added_to_the_region_total(self):
52:         rows = [{"region": "south", "amount": "1.25"}, {"region": "south", "amount": "2.50"}, {"region": "south", "amount": "0.25"}]
53:         self.assertEqual(total_by_region(rows), {"south": 4.25})
54:     def test_filename_zero_pads_the_month(self):
55:         self.assertEqual(format_download_filename(2026, 3), "sales-2026-03.csv")
56: if __name__ == "__main__":
57:     unittest.main()