"""Page object for the 'Student Survey' form at /survey."""
from selenium.webdriver.common.by import By

from pages.survey_fields import SurveyFieldsPage


class SurveyFormPage(SurveyFieldsPage):
    path = "/survey"

    HEADING = (By.CSS_SELECTOR, ".survey-form h1")
    RESET = (By.XPATH, "//button[contains(normalize-space(.), 'Reset Form')]")
    LIKES_ERROR = (By.CSS_SELECTOR, ".checkbox-section > div.text-danger")
    INTEREST_ERROR = (By.CSS_SELECTOR, ".radio-section > div.text-danger")

    def wait_until_loaded(self):
        self.visible(self.field("firstName"))
        return self

    def heading(self):
        return self.visible(self.HEADING).text.strip()

    def reset(self):
        self.click(self.RESET)

    def submit_and_accept_alert(self):
        """Submit a valid form; return the text of the success alert."""
        self.submit()
        return self.accept_alert()

    def likes_error(self):
        return self.visible(self.LIKES_ERROR).text.strip()

    def interest_error(self):
        return self.visible(self.INTEREST_ERROR).text.strip()
