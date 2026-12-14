"""Behaviour shared by every page object."""
from urllib.parse import urlparse

from selenium.common.exceptions import NoAlertPresentException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

DEFAULT_TIMEOUT = 10


class BasePage:
    path = "/"

    NAV_HOME = (By.CSS_SELECTOR, "nav a.nav-link[href='/']")
    NAV_SURVEY = (By.CSS_SELECTOR, "nav a.nav-link[href='/survey']")
    NAV_SURVEYS = (By.CSS_SELECTOR, "nav a.nav-link[href='/surveys']")

    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, DEFAULT_TIMEOUT)

    # ---- navigation -------------------------------------------------------
    def open(self):
        self.driver.get(self.base_url + self.path)
        self.wait_until_loaded()
        return self

    def wait_until_loaded(self):
        """Override in subclasses to wait for page-specific content."""
        return self

    @property
    def current_path(self):
        return urlparse(self.driver.current_url).path or "/"

    def wait_for_path(self, path):
        self.wait.until(lambda d: self.current_path.rstrip("/") == path.rstrip("/"))

    # ---- element helpers --------------------------------------------------
    def find(self, locator):
        return self.wait.until(EC.presence_of_element_located(locator))

    def find_all(self, locator):
        return self.driver.find_elements(*locator)

    def visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def is_present(self, locator):
        return len(self.driver.find_elements(*locator)) > 0

    def scroll_to(self, element):
        # Bootstrap sets `scroll-behavior: smooth`; an animated scroll makes the
        # element move under the cursor, so always scroll instantly.
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center', inline: 'nearest', behavior: 'instant'});", element
        )
        return element

    def click(self, locator):
        element = self.wait.until(EC.presence_of_element_located(locator))
        self.scroll_to(element)
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type(self, locator, text):
        element = self.find(locator)
        self.scroll_to(element)
        element.clear()
        element.send_keys(text)

    def set_value_js(self, locator, value):
        """Set an input's value and fire the events Vue's v-model listens to.

        Used for <input type="date">, whose keyboard format differs per browser
        and locale.
        """
        element = self.find(locator)
        self.driver.execute_script(
            "arguments[0].value = arguments[1];"
            "arguments[0].dispatchEvent(new Event('input', {bubbles: true}));"
            "arguments[0].dispatchEvent(new Event('change', {bubbles: true}));",
            element,
            value,
        )

    def value_of(self, locator):
        return self.find(locator).get_attribute("value")

    # ---- alerts -----------------------------------------------------------
    def accept_alert(self, timeout=DEFAULT_TIMEOUT):
        """Wait for a window.alert, accept it and return its text."""
        alert = WebDriverWait(self.driver, timeout).until(EC.alert_is_present())
        text = alert.text
        alert.accept()
        return text

    def alert_appears(self, timeout=2):
        try:
            WebDriverWait(self.driver, timeout).until(EC.alert_is_present())
            return True
        except TimeoutException:
            return False

    def has_open_alert(self):
        try:
            self.driver.switch_to.alert
            return True
        except NoAlertPresentException:
            return False

    # ---- navbar -----------------------------------------------------------
    def go_home(self):
        self.click(self.NAV_HOME)

    def go_to_survey_form(self):
        self.click(self.NAV_SURVEY)

    def go_to_survey_list(self):
        self.click(self.NAV_SURVEYS)

    def active_nav_text(self):
        return self.find((By.CSS_SELECTOR, "nav a.nav-link.active")).text.strip()
