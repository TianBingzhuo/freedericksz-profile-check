"""Regression checks on synthetic inputs. Run with python -m unittest -v."""

import math
import unittest
import xml.etree.ElementTree as ET

from draw import plot
from profile_check import elliptic_f, max_error, perturb, reference, residual, shooting


class ProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = reference(1.5, 128)
        cls.profiles = {n: shooting(1.5, n) for n in (32, 64, 128)}
        cls.clean = cls.profiles[128]
        cls.changed = perturb(cls.clean)

    def test_standard_integral_at_zero_modulus(self):
        self.assertAlmostEqual(elliptic_f(math.pi/2, 0), math.pi/2)

    def test_refining_quadrature(self):
        self.assertLess(max_error(reference(1.5, 128, panels=256), self.reference), 1e-9)

    def test_field_range_and_nonzero_branch(self):
        for r in (1.1, 1.5, 2.0):
            with self.subTest(r=r):
                y = shooting(r, 128)
                self.assertEqual(y[0], 0)
                self.assertLess(abs(y[-1]), 1e-8)
                self.assertTrue(all(0 < t < math.pi/2 for t in y[1:-1]))
                self.assertTrue(all(y[i] < y[i+1] for i in range(64)))
                self.assertLess(max_error(y, y[::-1]), 1e-8)
                self.assertLess(max_error(y, reference(r, 128)), 5e-8)

    def test_fourth_order_shooting(self):
        errors = [max_error(y, self.reference[::128//n]) for n, y in self.profiles.items()]
        for coarse, fine in zip(errors, errors[1:]):
            self.assertTrue(14 < coarse/fine < 18, errors)

    def test_second_order_discrete_residual(self):
        errors = [residual(1.5, y) for y in self.profiles.values()]
        for coarse, fine in zip(errors, errors[1:]):
            self.assertTrue(3.7 < coarse/fine < 4.3, errors)
        self.assertLess(errors[-1], 0.004)
        self.assertGreater(residual(1.5, self.changed), 8)

    def test_three_samples_miss_distortion(self):
        self.assertEqual(max_error(self.changed, self.clean, three_only=True), 0)
        self.assertLess(max_error(self.changed, self.reference, three_only=True), 1e-7)
        self.assertLess(max_error(self.clean, self.reference), 1e-7)
        self.assertGreater(max_error(self.changed, self.reference), 0.06)
        self.assertLess(max_error(self.changed, self.changed[::-1]), 1e-8)

    def test_guards(self):
        for r, n in [(1.0, 64), (2.1, 64), (math.nan, 64), (1.5, 33), (1.5, 0)]:
            for solver in (reference, shooting):
                with self.assertRaises(ValueError):
                    solver(r, n)
        with self.assertRaises(ValueError):
            max_error(self.clean, self.reference[:-1])
        with self.assertRaises(ValueError):
            max_error([0, math.nan, 0], [0, 0, 0], three_only=True)
        with self.assertRaises(ValueError):
            elliptic_f(0.5, 0.7, 3)

    def test_figure_has_six_sample_markers(self):
        document = ET.fromstring(plot(1.5, self.reference, self.changed))
        self.assertEqual(len(document.findall(".//{*}circle")), 6)


if __name__ == "__main__":
    unittest.main()
