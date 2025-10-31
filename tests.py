import unittest
import evaluator

class TestExpressionProcessor(unittest.TestCase):
    def setUp(self):
        self.ex = evaluator.ExpressionProcessor({'a': 10, 'b': 20, 'var': 2})

    def test_happy_path(self):
        res = self.ex.calculate('1+(2^3-4)+a-b')
        self.assertEqual(-5, res)

    def test_expression_with_spaces(self):
        res = self.ex.calculate('1 + 2')
        self.assertEqual(3, res)

    def test_multi_character_variables(self):
        res = self.ex.calculate('var+b-a')
        self.assertEqual(12, res)

    def test_floating_point_numbers(self):
        res = self.ex.calculate('1.5 + 2.5')
        self.assertEqual(4.0, res)

    def test_division(self):
        res = self.ex.calculate('10 / 4')
        self.assertEqual(2.5, res)

    def test_division_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            self.ex.calculate('1 / 0')

    def test_unary_minus(self):
        res = self.ex.calculate('-5 + 10')
        self.assertEqual(5, res)

    def test_operator_precedence(self):
        res = self.ex.calculate('2 + 3 * 4')
        self.assertEqual(14, res)

    def test_invalid_expression(self):
        with self.assertRaises(Exception):
            self.ex.calculate('1 +')

if __name__ == '__main__':
    unittest.main()
