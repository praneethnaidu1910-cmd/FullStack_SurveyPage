"""The survey fields shared by the create form and the edit page.

Both Vue components render the same inputs with the same ids, so the
locators and helpers live here once.
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage

TEXT_FIELDS = ("firstName", "lastName", "address", "city", "state", "zip", "phoneNumber", "email")


class SurveyFieldsPage(BasePage):
    FORM = (By.CSS_SELECTOR, "form")
    RECOMMENDATION = (By.ID, "recommendation")
    COMMENTS = (By.ID, "comments")
    SURVEY_DATE = (By.ID, "surveyDate")
    SUBMIT = (By.CSS_SELECTOR, "form button[type='submit']")
    FIELD_ERRORS = (By.CSS_SELECTOR, "form .invalid-feedback, form .text-danger.mt-2")

    @staticmethod
    def field(field_id):
        return (By.ID, field_id)

    @staticmethod
    def liked_checkbox(value):
        return (By.ID, f"like-{value}")

    @staticmethod
    def interest_radio(value):
        return (By.ID, f"interest-{value}")

    # ---- writing ----------------------------------------------------------
    def fill(self, survey):
        """Fill the form from a survey dict. Keys that are missing or empty are left alone."""
        for name in TEXT_FIELDS:
            if survey.get(name):
                self.type(self.field(name), survey[name])
        if survey.get("likedMost"):
            self.set_liked_most(survey["likedMost"])
        if survey.get("interestSource"):
            self.choose_interest(survey["interestSource"])
        if survey.get("recommendation"):
            self.choose_recommendation(survey["recommendation"])
        if survey.get("comments"):
            self.type(self.COMMENTS, survey["comments"])
        if "surveyDate" in survey:
            self.set_survey_date(survey["surveyDate"])
        return self

    def set_liked_most(self, values):
        """Tick exactly the given checkboxes and untick the rest."""
        for box in self.find_all((By.CSS_SELECTOR, "input[type='checkbox'][id^='like-']")):
            wanted = box.get_attribute("value") in values
            if box.is_selected() != wanted:
                self.scroll_to(box)
                box.click()

    def choose_interest(self, value):
        self.click(self.interest_radio(value))

    def choose_recommendation(self, text):
        element = self.find(self.RECOMMENDATION)
        self.scroll_to(element)
        Select(element).select_by_visible_text(text)

    def set_survey_date(self, iso_date):
        self.set_value_js(self.SURVEY_DATE, iso_date or "")

    def submit(self):
        self.click(self.SUBMIT)

    def disable_browser_validation(self):
        """Turn off HTML5 constraint checks so the Vue validation runs on its own."""
        self.driver.execute_script("document.querySelector('form').noValidate = true;")

    # ---- reading ----------------------------------------------------------
    def read(self):
        """Current form contents, in the same shape as the API payload."""
        data = {name: self.value_of(self.field(name)) for name in TEXT_FIELDS}
        data["likedMost"] = [
            box.get_attribute("value")
            for box in self.find_all((By.CSS_SELECTOR, "input[type='checkbox'][id^='like-']"))
            if box.is_selected()
        ]
        checked = [r for r in self.find_all((By.CSS_SELECTOR, "input[type='radio'][id^='interest-']")) if r.is_selected()]
        data["interestSource"] = checked[0].get_attribute("value") if checked else ""
        data["recommendation"] = Select(self.find(self.RECOMMENDATION)).first_selected_option.get_attribute("value")
        data["comments"] = self.value_of(self.COMMENTS)
        data["surveyDate"] = self.value_of(self.SURVEY_DATE)
        return data

    def validity(self, locator):
        """The browser's ValidityState for an input, as a dict."""
        element = self.find(locator)
        return self.driver.execute_script(
            "const v = arguments[0].validity;"
            "return {valid: v.valid, valueMissing: v.valueMissing,"
            " patternMismatch: v.patternMismatch, typeMismatch: v.typeMismatch};",
            element,
        )

    def form_is_valid(self):
        return self.driver.execute_script("return document.querySelector('form').checkValidity();")

    def error_messages(self):
        """Vue validation messages currently shown, keyed by field id where possible."""
        return [e.text.strip() for e in self.find_all(self.FIELD_ERRORS) if e.text.strip()]

    def error_for(self, field_id):
        locator = (By.CSS_SELECTOR, f"#{field_id} ~ .invalid-feedback")
        return self.visible(locator).text.strip()

    def is_marked_invalid(self, field_id):
        return "is-invalid" in (self.find(self.field(field_id)).get_attribute("class") or "")
