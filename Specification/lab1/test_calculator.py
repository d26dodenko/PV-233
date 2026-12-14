import runpy
import unittest
from unittest.mock import patch
from io import StringIO

from calculator import (
    add,
    subtract,
    multiply,
    divide,
    calculate,
    main
)


class TestCalculator(unittest.TestCase):

    # Тесты математических операций

    def test_add(self):
        self.assertEqual(add(5, 3), 8)

    def test_subtract(self):
        self.assertEqual(subtract(5, 3), 2)

    def test_multiply(self):
        self.assertEqual(multiply(5, 3), 15)

    def test_divide(self):
        self.assertEqual(divide(10, 2), 5)

    # Тест деления на ноль

    def test_divide_by_zero(self):
        with self.assertRaises(ValueError):
            divide(10, 0)

    # Тесты функции calculate

    def test_calculate_add(self):
        self.assertEqual(calculate(4, 6, "+"), 10)

    def test_calculate_subtract(self):
        self.assertEqual(calculate(8, 3, "-"), 5)

    def test_calculate_multiply(self):
        self.assertEqual(calculate(4, 5, "*"), 20)

    def test_calculate_divide(self):
        self.assertEqual(calculate(10, 2, "/"), 5)

    # Тест неизвестной операции

    def test_invalid_operation(self):
        with self.assertRaises(ValueError):
            calculate(5, 2, "%")

    # Тест успешной работы главной функции

    @patch("builtins.input", side_effect=["10", "+", "5"])
    @patch("sys.stdout", new_callable=StringIO)
    def test_main_success(self, mock_output, mock_input):
        main()
        self.assertIn(
            "Результат: 15.0",
            mock_output.getvalue()
        )

    # Тест обработки ошибки в главной функции

    @patch("builtins.input", side_effect=["10", "/", "0"])
    @patch("sys.stdout", new_callable=StringIO)
    def test_main_error(self, mock_output, mock_input):
        main()
        self.assertIn(
            "Ошибка:",
            mock_output.getvalue()
        )

    @patch("builtins.input", side_effect=["10", "+", "5"])
    @patch("sys.stdout", new_callable=StringIO)
    def test_script_entry_point(self, mock_output, mock_input):
        runpy.run_path("calculator.py", run_name="__main__")
        self.assertIn("Результат: 15.0", mock_output.getvalue())

if __name__ == "__main__":
    unittest.main()
