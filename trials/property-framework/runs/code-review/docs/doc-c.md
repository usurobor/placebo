1: CL description: Add overdue fines to the library checkout service.
2: Members are charged 25 cents for each day a book is overdue, up to a cap of 10 dollars per book; staff pay nothing, and seniors have their first loan waived. The checkout slip now also shows the amount owed.
3: Tests are in this CL.
4: File: library/fines.py
5: from datetime import date
6: from decimal import Decimal
7: DAILY_FINE = Decimal("0.25")
8: MAXIMUM_FINE_PER_BOOK = Decimal("10.00")
9: def days_overdue(due_date: date, returned_date: date) -> int:
10:     """Return how many whole days after the due date the book came back, or 0 if it was on time."""
11:     return max((returned_date - due_date).days, 0)
12: def overdue_fine(due_date: date, returned_date: date) -> Decimal:
13:     """Return the fine owed for one book: 25 cents per overdue day, never more than 10 dollars."""
14:     return min(DAILY_FINE * days_overdue(due_date, returned_date), MAXIMUM_FINE_PER_BOOK)
15: def amount_owed(loans: list[tuple[date, date]], is_staff: bool, is_senior: bool) -> Decimal:
16:     """Return what the member owes for returned loans, each given as (due date, returned date): nothing for staff, and nothing for a senior's first loan."""
17:     return Decimal("0") if is_staff else sum((overdue_fine(due_date, returned_date) for due_date, returned_date in (loans[1:] if is_senior else loans)), Decimal("0"))
18: # Do not show amounts on the checkout slip; patrons dispute them at the desk and the billing service sends the statement.
19: def notice_text(loans: list[tuple[date, date]], member_name: str, is_staff: bool, is_senior: bool) -> str:
20:     """Return the text for the checkout slip, or an empty string if the member owes nothing."""
21:     owed = amount_owed(loans, is_staff, is_senior)
22:     return f"{member_name} owes ${owed:.2f}" if owed > 0 else ""
23: File: library/fines_test.py
24: import unittest
25: from datetime import date
26: from decimal import Decimal
27: from library.fines import MAXIMUM_FINE_PER_BOOK, amount_owed, days_overdue, notice_text, overdue_fine
28: LOANS = [(date(2026, 3, 1), date(2026, 3, 3)), (date(2026, 3, 1), date(2026, 3, 5))]
29: class FinesTest(unittest.TestCase):
30:     def test_a_book_returned_on_the_due_date_is_zero_days_overdue(self):
31:         self.assertEqual(days_overdue(date(2026, 3, 1), date(2026, 3, 1)), 0)
32:     def test_a_book_returned_early_is_zero_days_overdue(self):
33:         self.assertEqual(days_overdue(date(2026, 3, 10), date(2026, 3, 1)), 0)
34:     def test_days_overdue_counts_each_calendar_day_across_february(self):
35:         self.assertEqual(days_overdue(date(2026, 2, 27), date(2026, 3, 2)), 4)
36:     def test_four_days_overdue_costs_one_dollar(self):
37:         self.assertEqual(overdue_fine(date(2026, 3, 1), date(2026, 3, 5)), Decimal("1.00"))
38:     def test_the_fine_stops_at_the_per_book_maximum(self):
39:         self.assertEqual(overdue_fine(date(2026, 1, 1), date(2026, 6, 1)), MAXIMUM_FINE_PER_BOOK)
40:     def test_amount_owed_adds_each_loan(self):
41:         self.assertEqual(amount_owed(LOANS, False, False), Decimal("1.50"))
42:     def test_staff_owe_nothing(self):
43:         self.assertEqual(amount_owed(LOANS, True, False), Decimal("0"))
44:     def test_a_senior_is_not_charged_for_the_first_loan(self):
45:         self.assertEqual(amount_owed(LOANS, False, True), Decimal("1.00"))
46:     def test_fine_is_correct(self):
47:         self.assertEqual(notice_text(LOANS, "Priya", False, False), "Priya owes $1.50")
48:     def test_notice_is_empty_when_nothing_is_owed(self):
49:         self.assertEqual(notice_text([(date(2026, 3, 1), date(2026, 3, 1))], "Priya", False, False), "")
50: if __name__ == "__main__":
51:     unittest.main()