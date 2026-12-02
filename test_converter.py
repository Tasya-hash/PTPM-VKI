import unittest
from converter import Converter


class TestConverter(unittest.TestCase):
    def test_upper_boundary_100_7(self):
        self.assertEqual(Converter.do(100.7), 1000)

    def test_1(self):
        self.assertEqual(Converter.do(-100), -2000)

    def test_2(self):
        self.assertEqual(Converter.do(100), 100)
    def test_3(self):
        with self.assertRaises(ValueError):
            Converter.do(0)


    def test_just_above_upper_boundary(self):
        self.assertEqual(Converter.do(100.8), 1000)

    def test_large_value(self):
        self.assertEqual(Converter.do(9999.9), 1000)

    def test_just_below_upper_boundary(self):
        self.assertEqual(Converter.do(100.6), 100)

    def test_middle_positive(self):
        self.assertEqual(Converter.do(65.7), 65)

    def test_smallest_positive(self):
        self.assertEqual(Converter.do(0.1), 0)

    def test_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            Converter.do(0.0)

    def test_negative_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            Converter.do(-0.0)

    def test_lower_boundary_of_middle_negative(self):
        self.assertEqual(Converter.do(-30.4), -35)

    def test_middle_negative(self):
        self.assertEqual(Converter.do(-10.5), -15)

    def test_just_below_zero(self):
        self.assertEqual(Converter.do(-0.1), -5)

    def test_upper_boundary_of_low_negative(self):
        self.assertEqual(Converter.do(-30.5), -2000)

    def test_just_below_low_boundary(self):
        self.assertEqual(Converter.do(-30.6), -2000)

    def test_large_negative(self):
        self.assertEqual(Converter.do(-94.5), -2000)

    def test_very_large_negative(self):
        self.assertEqual(Converter.do(-9999.9), -2000)


if __name__ == "__main__":
    unittest.main()

#python -m unittest test_converter.py -v