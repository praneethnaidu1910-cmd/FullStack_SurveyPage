"""Page object for the edit page at /surveys/<id>/edit."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.survey_fields import SurveyFieldsPage


class SurveyEditPage(SurveyFieldsPage):
    HEADING = (By.CSS_SELECTOR, ".survey-edit h1")
    SPINNER = (By.CSS_SELECTOR, ".survey-edit .spinner-border")
    LOAD_ERROR = (By.CSS_SELECTOR, ".survey-edit .alert-danger")
    CANCEL = (By.XPATH, "//form//a[contains(normalize-space(.), 'Cancel')]")
    BACK_TO_SURVEYS = (By.XPATH, "//div[contains(@class,'alert-danger')]//a[contains(., 'Back to Surveys')]")

    def __init__(self, driver, base_url, survey_id=None):
        super().__init__(driver, base_url)
        self.survey_id = survey_id

    @property
    def path(self):
        return f"/surveys/{self.survey_id}/edit"

    def wait_until_loaded(self):
        """Wait until the survey has loaded: either the form or an error is shown."""
        self.wait.until(
            EC.any_of(
                EC.visibility_of_element_located(self.field("firstName")),
                EC.visibility_of_element_located(self.LOAD_ERROR),
            )
        )
        # The form exists before the data arrives; wait for v-model to fill it.
        if self.is_present(self.field("firstName")):
            self.wait.until(lambda d: self.value_of(self.field("firstName")) != "")
        return self

    def heading(self):
        return self.visible(self.HEADING).text.strip()

    def load_error(self):
        return self.visible(self.LOAD_ERROR).text.strip()

    def save_and_accept_alert(self):
        self.submit()
        return self.accept_alert()

    def cancel(self):
        self.click(self.CANCEL)

    def back_to_surveys(self):
        self.click(self.BACK_TO_SURVEYS)
