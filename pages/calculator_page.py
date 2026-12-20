from selenium.webdriver.common.by import By # поиск элементов
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
# selenium позволяет автоматизировать работу веб-браузеров и поддерживать эту автоматизацию
#Page Object Model («объектная модель страницы»)

# без ВПН не работает!!!
class CalculatorPage:
    URL = "https://www.globalsqa.com/angularJs-protractor/SimpleCalculator/"

    _FIRST_INPUT = (By.CSS_SELECTOR, "input[ng-model='a']")
    _SECOND_INPUT = (By.CSS_SELECTOR, "input[ng-model='b']")
    _OPERATOR_SELECT = (By.CSS_SELECTOR, "select[ng-model='operation']")
    _RESULT = (By.TAG_NAME, "b")

    _FIRST_INPUT_FALLBACK = (By.XPATH, "(//input)[1]")
    _SECOND_INPUT_FALLBACK = (By.XPATH, "(//input)[2]")
    _OPERATOR_SELECT_FALLBACK = (By.XPATH, "(//select)[1]")
    _RESULT_FALLBACK = (By.XPATH, "//b[contains(text(), '=')]")

    def __init__(self, driver, timeout=30):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        # открывает страницу. ретраи не нужны: драйвер один на прогон
        self.driver.get(self.URL)
        self.wait.until(lambda d: d.execute_script(
            "return document.readyState") == "complete") # ждет прогржения страницы "готов к работе"
        self.wait.until(lambda d: len(d.find_elements(By.TAG_NAME, "input")) >= 2) #пока не прогрузится хотя бы 2 элемента
        return self # для цепочки вызовов

    def reset(self):
        # сброс состояния калькулятора без перезагрузки страницы
        self.driver.refresh()
        self.wait.until(lambda d: len(d.find_elements(By.TAG_NAME, "input")) >= 2)
        return self

    def _find(self, locator, fallback=None):
        try:
            return self.wait.until(EC.element_to_be_clickable(locator)) # ждет когда станет кликабельным
        except Exception:
            if fallback: # пробует искать запасной элемент
                return self.wait.until(EC.element_to_be_clickable(fallback))
            raise

    #value - значение
    def _set_value(self, locator, value, fallback=None):
        element = self._find(locator, fallback)
        element.clear()
        element.send_keys(str(value))

    def _get_text(self, locator, fallback=None):
        try:
            el = self.wait.until(EC.visibility_of_element_located(locator))
        except Exception:
            if fallback:
                el = self.wait.until(EC.visibility_of_element_located(fallback))
            else:
                raise
        return (el.text or "").strip() #strip - удаление пробелов

    def enter_first_number(self, number):
        self._set_value(self._FIRST_INPUT, number, self._FIRST_INPUT_FALLBACK)

    def enter_second_number(self, number):
        self._set_value(self._SECOND_INPUT, number, self._SECOND_INPUT_FALLBACK)

    def select_operation(self, operation):
        el = self._find(self._OPERATOR_SELECT, self._OPERATOR_SELECT_FALLBACK)
        Select(el).select_by_value(operation)

    def get_result(self):
        full_text = self._get_text(self._RESULT, self._RESULT_FALLBACK)
        if "=" in full_text:
            return full_text.split("=")[-1].strip()
        return full_text

    def calculate(self, first, second, operation):
        self.enter_first_number(first)
        self.enter_second_number(second)
        self.select_operation(operation)
        return self.get_result()