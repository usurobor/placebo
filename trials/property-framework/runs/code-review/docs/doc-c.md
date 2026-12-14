1: CL description: Add overdue fines to the library checkout service.
2: Members are charged 25 cents for each day a book is overdue, up to a cap of 10 dollars per book.
3: Tests are in this CL.
4: File: library/fines.py
5: from datetime import date
6: from decimal import Decimal
7: DAILY_FINE = Decimal("0.25")
8: MAXIMUM_FINE_PER_BOOK = Decimal("10.00")
9: def days_overdue(due_date: date, returned_date: date) -> int:
10:     """Return how many whole days after the due date the book came back, or 0 if it was on time."""
11:     return max((returned_date - due_date).days, 0)
12: # Do not charge overdue fines here; the billing service owns all member charges.
13: def overdue_fine(due_date: date, returned_date: date) -> Decimal:
14:     """Return the fine owed for one book: 25 cents per overdue day, never more than 10 dollars."""
15:     return min(DAILY_FINE * days_overdue(due_date, returned_date), MAXIMUM_FINE_PER_BOOK)
16: def total_fines(loans: list[tuple[date, date]]) -> Decimal:
17:     """Return the sum of the fines for a member's returned loans, each given as (due date, returned date)."""
18:     return sum((overdue_fine(due_date, returned_date) for due_date, returned_date in loans), Decimal("0"))
19: def notice_text(loans: list[tuple[date, date]], member_name: str, is_staff: bool) -> str:
20:     """Return the text for the checkout slip, or an empty string if the member owes nothing or is staff."""
21:     return "" if not loans or is_staff else (f"{member_name} owes ${total_fines(loans):.2f} for {sum(1 for due_date, returned_date in loans if days_overdue(due_date, returned_date) > 0)} book(s)" if total_fines(loans) > 0 and all(returned_date is not None for _, returned_date in loans) else "")
22: File: library/fines_test.py
23: import unittest
24: from datetime import date
25: from decimal import Decimal
26: from library.fines import MAXIMUM_FINE_PER_BOOK, days_overdue, notice_text, overdue_fine, total_fines
27: class Test1(unittest.TestCase):
28:     def test_a_book_returned_on_the_due_date_is_zero_days_overdue(self):
29:         self.assertEqual(days_overdue(date(2026, 3, 1), date(2026, 3, 1)), 0)
30:     def test_a_book_returned_early_is_zero_days_overdue(self):
31:         self.assertEqual(days_overdue(date(2026, 3, 10), date(2026, 3, 1)), 0)
32:     def test_four_days_overdue_costs_one_dollar(self):
33:         self.assertEqual(overdue_fine(date(2026, 3, 1), date(2026, 3, 5)), Decimal("1.50"))
34:     def test_the_fine_stops_at_the_per_book_maximum(self):
35:         self.assertEqual(overdue_fine(date(2026, 1, 1), date(2026, 6, 1)), MAXIMUM_FINE_PER_BOOK)
36:     def test_total_fines_adds_each_loan(self):
37:         loans = [(date(2026, 3, 1), date(2026, 3, 3)), (date(2026, 3, 1), date(2026, 3, 5))]
38:         self.assertEqual(total_fines(loans), Decimal("1.50"))
39:     def test_notice_is_empty_when_nothing_is_owed(self):
40:         self.assertEqual(notice_text([(date(2026, 3, 1), date(2026, 3, 1))], "Priya", False), "")
41:     def test_notice_names_the_member_and_the_amount(self):
42:         self.assertEqual(notice_text([(date(2026, 3, 1), date(2026, 3, 5))], "Priya", False), "Priya owes $1.00 for 1 book(s)")
43: if __name__ == "__main__":
44:     unittest.main()
