1: CL description: Add a converter for recipe quantities between metric and US units.
2: It is used by the print view so that a recipe can be shown in either unit system.
3: Tests for the converter are in the same CL.
4: File: recipes/units.py
5: from dataclasses import dataclass
6: from enum import Enum
7: class UnitSystem(Enum):
8:     """The measurement system a recipe quantity is shown in."""
9:     METRIC = "metric"
10:     US = "us"
11: @dataclass(frozen=True)
12: class Quantity:
13:     """A recipe amount of a liquid, stored in millilitres so conversions never lose precision."""
14:     millilitres: float
15: MILLILITRES_PER_US_CUP = 236.588
16: def to_cups(quantity: Quantity) -> float:
17:     """Return the quantity as a number of US cups."""
18:     return quantity.millilitres / MILLILITRES_PER_US_CUP
19: def from_cups(cups: float) -> Quantity:
20:     """Return the quantity equal to the given number of US cups; raises ValueError if cups is negative."""
21:     if cups < 0:
22:         raise ValueError("cups must not be negative")
23:     return Quantity(cups * MILLILITRES_PER_US_CUP)
24: def format_for_display(quantity: Quantity, system: UnitSystem) -> str:
25:     """Return the quantity as text in the given unit system: cups to two decimals, or whole millilitres."""
26:     if system is UnitSystem.US:
27:         return f"{round(to_cups(quantity), 2)} cups"
28:     return f"{round(quantity.millilitres)} ml"
29: File: recipes/units_test.py
30: import unittest
31: from recipes.units import MILLILITRES_PER_US_CUP, Quantity, UnitSystem, format_for_display, from_cups, to_cups
32: class UnitConversionTest(unittest.TestCase):
33:     def test_one_cup_is_the_cup_constant_in_millilitres(self):
34:         self.assertAlmostEqual(from_cups(1).millilitres, MILLILITRES_PER_US_CUP)
35:     def test_zero_cups_is_zero_millilitres(self):
36:         self.assertEqual(from_cups(0).millilitres, 0)
37:     def test_to_cups_inverts_from_cups(self):
38:         self.assertAlmostEqual(to_cups(from_cups(2.5)), 2.5)
39:     def test_from_cups_rejects_negative_amounts(self):
40:         with self.assertRaises(ValueError):
41:             from_cups(-1)
42:     def test_us_display_shows_cups_to_two_decimals(self):
43:         self.assertEqual(format_for_display(Quantity(236.588), UnitSystem.US), "1.0 cups")
44:     def test_metric_display_rounds_to_whole_millilitres(self):
45:         self.assertEqual(format_for_display(Quantity(250.4), UnitSystem.METRIC), "250 ml")
46: if __name__ == "__main__":
47:     unittest.main()
