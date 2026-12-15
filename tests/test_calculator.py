import unittest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from pages.calculator_page import CalculatorPage


class TestSimpleCalculator(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        options = Options()
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1280,900")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        cls.driver = webdriver.Chrome(options=options)
        cls.driver.implicitly_wait(0)
        cls.page = CalculatorPage(cls.driver)
        cls.page.open()                      # единственный GET на весь прогон

    @classmethod
    def tearDownClass(cls):
        try:
            cls.driver.quit()
        except Exception:
            pass

    def setUp(self):
        # Не перезагружаем страницу — только очищаем поля перед каждым тестом
        self.page.reset()

    # ---------- Арифметика ----------
    def test_addition(self):
        self.assertEqual(self.page.calculate(2, 3, "+"), "5")

    def test_subtraction(self):
        self.assertEqual(self.page.calculate(10, 4, "-"), "6")

    def test_multiplication(self):
        self.assertEqual(self.page.calculate(6, 7, "*"), "42")

    def test_division(self):
        self.assertEqual(self.page.calculate(20, 5, "/"), "4")

    @unittest.skip("Калькулятор GlobalSQA не поддерживает операцию %")
    def test_modulo(self):
        ...

    @unittest.skip("Калькулятор GlobalSQA не поддерживает операцию %")
    def test_modulo_by_zero(self):
        ...

    # ---------- Граничные значения ----------
    def test_zero_operands(self):
        self.assertEqual(self.page.calculate(0, 0, "+"), "0")

    def test_negative_numbers(self):
        self.assertEqual(self.page.calculate(-5, 3, "+"), "-2")

    def test_float_numbers(self):
        self.assertEqual(self.page.calculate(1.5, 2, "*"), "3")

    def test_large_numbers(self):
        self.assertEqual(self.page.calculate(1000000, 2, "*"), "2000000")

    # ---------- Смена операции ----------
    def test_change_operation_updates_result(self):
        self.page.enter_first_number(8)
        self.page.enter_second_number(2)
        self.page.select_operation("+")
        self.assertEqual(self.page.get_result(), "10")
        self.page.select_operation("*")
        self.assertEqual(self.page.get_result(), "16")


if __name__ == "__main__":
    unittest.main()