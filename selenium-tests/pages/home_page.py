"""Page object for the landing page at /."""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class HomePage(BasePage):
    path = "/"

    HEADING = (By.CSS_SELECTOR, ".home h1")
    TAKE_SURVEY = (By.XPATH, "//div[contains(@class,'home')]//a[normalize-space(.)='Take Survey']")
    VIEW_SURVEYS = (By.XPATH, "//div[contains(@class,'home')]//a[normalize-space(.)='View Surveys']")

    def wait_until_loaded(self):
        self.visible(self.HEADING)
        return self

    def heading(self):
        return self.visible(self.HEADING).text.strip()

    def take_survey(self):
        self.click(self.TAKE_SURVEY)

    def view_surveys(self):
        self.click(self.VIEW_SURVEYS)
