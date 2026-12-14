"""Page object for the 'All Surveys' list at /surveys, including its two modals."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class SurveyListPage(BasePage):
    path = "/surveys"

    HEADING = (By.CSS_SELECTOR, ".survey-list h1")
    ROWS = (By.CSS_SELECTOR, ".survey-list table tbody tr")
    EMPTY_MESSAGE = (By.CSS_SELECTOR, ".survey-list .alert-info")
    LOAD_ERROR = (By.CSS_SELECTOR, ".survey-list .alert-danger")
    CREATE_SURVEY_LINK = (By.XPATH, "//div[contains(@class,'alert-info')]//a[contains(., 'Create a Survey')]")
    NEW_SURVEY_LINK = (By.XPATH, "//a[contains(normalize-space(.), 'New Survey')]")

    DETAILS_MODAL = (By.ID, "surveyDetailsModal")
    DETAILS_BODY = (By.CSS_SELECTOR, "#surveyDetailsModal .modal-body")
    DETAILS_CLOSE = (By.CSS_SELECTOR, "#surveyDetailsModal .modal-footer button.btn-secondary")
    DETAILS_EDIT = (By.CSS_SELECTOR, "#surveyDetailsModal .modal-footer a.btn-primary")

    DELETE_MODAL = (By.ID, "deleteConfirmModal")
    DELETE_BODY = (By.CSS_SELECTOR, "#deleteConfirmModal .modal-body")
    DELETE_CONFIRM = (By.CSS_SELECTOR, "#deleteConfirmModal .modal-footer button.btn-danger")
    DELETE_CANCEL = (By.CSS_SELECTOR, "#deleteConfirmModal .modal-footer button.btn-secondary")

    def wait_until_loaded(self):
        """Wait until the spinner is gone and the table, empty message or error is shown."""
        self.wait.until(
            EC.any_of(
                EC.visibility_of_element_located(self.ROWS),
                EC.visibility_of_element_located(self.EMPTY_MESSAGE),
                EC.visibility_of_element_located(self.LOAD_ERROR),
            )
        )
        return self

    # ---- table ------------------------------------------------------------
    def rows(self):
        """Table rows as dicts: number, name, email, date, recommendation."""
        result = []
        for row in self.find_all(self.ROWS):
            cells = [c.text.strip() for c in row.find_elements(By.TAG_NAME, "td")]
            result.append(
                {
                    "number": cells[0],
                    "name": cells[1],
                    "email": cells[2],
                    "date": cells[3],
                    "recommendation": cells[4],
                }
            )
        return result

    def row_count(self):
        return len(self.find_all(self.ROWS))

    def names(self):
        return [r["name"] for r in self.rows()]

    def _row(self, name):
        locator = (By.XPATH, f"//table//tbody/tr[td[2][normalize-space(.)='{name}']]")
        return self.find(locator)

    def _row_button(self, name, label):
        row = self._row(name)
        button = row.find_element(By.XPATH, f".//*[self::button or self::a][contains(normalize-space(.), '{label}')]")
        self.scroll_to(button)
        return button

    def recommendation_badge_class(self, name):
        return self._row(name).find_element(By.CSS_SELECTOR, "td:nth-child(5) span").get_attribute("class")

    def empty_message(self):
        return self.visible(self.EMPTY_MESSAGE).text.strip()

    def click_create_survey(self):
        self.click(self.CREATE_SURVEY_LINK)

    def click_new_survey(self):
        self.click(self.NEW_SURVEY_LINK)

    # ---- view modal -------------------------------------------------------
    def view(self, name):
        self._row_button(name, "View").click()
        self.visible(self.DETAILS_MODAL)
        return self.visible(self.DETAILS_BODY).text

    def close_details(self):
        self.click(self.DETAILS_CLOSE)
        self.wait.until(EC.invisibility_of_element_located(self.DETAILS_MODAL))

    def edit_from_details(self):
        self.click(self.DETAILS_EDIT)

    # ---- edit / delete ----------------------------------------------------
    def edit(self, name):
        self._row_button(name, "Edit").click()

    def request_delete(self, name):
        self._row_button(name, "Delete").click()
        self.visible(self.DELETE_MODAL)
        return self.visible(self.DELETE_BODY).text

    def confirm_delete(self):
        """Confirm in the modal and return the text of the success alert."""
        self.click(self.DELETE_CONFIRM)
        return self.accept_alert()

    def cancel_delete(self):
        self.click(self.DELETE_CANCEL)
        self.wait.until(EC.invisibility_of_element_located(self.DELETE_MODAL))
