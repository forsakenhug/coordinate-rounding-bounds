from fractions import Fraction
from pathlib import Path
import subprocess
import sys
import unittest

from coordinate_bounds import bounds

ORIGIN = ("0", "0", "0")


class BoundsTest(unittest.TestCase):
    def test_coarse_mixed_units(self):
        self.assertEqual(bounds(("1.0000", "0", "0"), "0.0001", "in",
                                ("25.401", "0", "0"), "0.001", "mm", "0.001")[0],
                         "inconclusive")

    def test_same_exported_point_is_not_identity(self):
        self.assertEqual(bounds(ORIGIN, "0.01", "mm", ORIGIN, "0.01", "mm", "0")[0],
                         "inconclusive")

    def test_clear_shift_outside_even_after_rounding(self):
        self.assertEqual(bounds(ORIGIN, "0.001", "mm", ("0.010", "0", "0"),
                                "0.001", "mm", "0.001")[0], "outside")

    def test_upper_bound_on_boundary_is_within(self):
        self.assertEqual(bounds(ORIGIN, "0", "mm", ("3", "4", "0"),
                                "0", "mm", "5"), ("within", Fraction(25), Fraction(25)))

    def test_diagonal_cannot_be_treated_as_one_axis(self):
        self.assertEqual(bounds(ORIGIN, "0.002", "mm", ORIGIN, "0", "mm", "0.001")[2],
                         Fraction(3, 1000000))

    def test_symmetric_with_negative_coordinates_and_units(self):
        a = (("-1.0000", "-2", "0"), "0.0001", "in")
        b = (("-25.401", "-50.8", "0"), "0.001", "mm")
        self.assertEqual(bounds(*a, *b, "0.001"), bounds(*b, *a, "0.001"))

    def test_invalid_inputs(self):
        for step, tolerance in [("-0.01", "1"), ("NaN", "1"), ("0", "-1")]:
            with self.subTest(step=step, tolerance=tolerance):
                with self.assertRaises(ValueError):
                    bounds(ORIGIN, step, "mm", ORIGIN, "0", "mm", tolerance)

    def test_public_cli_returns_distinct_uncertainty_exit(self):
        tool = Path(__file__).with_name("coordinate_bounds.py")
        cli = [sys.executable, str(tool), "--a=1,0,0", "--a-step", "0.0001", "--a-unit", "in",
               "--b=25.401,0,0", "--b-step", "0.001", "--b-unit", "mm", "--tolerance-mm", "0.001"]
        result = subprocess.run(cli, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertTrue(result.stdout.startswith("inconclusive;"))
