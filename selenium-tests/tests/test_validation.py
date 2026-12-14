"""Required fields and bad input on the survey form.

The form validates in two layers:
  1. HTML5 constraints (required / pattern / type=email) in the browser, which
     block the submit before any JavaScript runs.
  2. The Vue component's own validateForm(), which shows messages under each field.

These tests check that bad data never reaches the backend, and check each
layer's behaviour.
"""
import pytest

from utils.data import make_survey

pytestmark = pytest.mark.validation

REQUIRED_FIELDS = [
    ("firstName", "firstName"),
    ("lastName", "lastName"),
    ("address", "address"),
    ("city", "city"),
    ("state", "state"),
    ("zip", "zip"),
    ("phoneNumber", "phoneNumber"),
    ("email", "email"),
    ("recommendation", "recommendation"),
    ("interestSource", "interest-friends"),
    ("surveyDate", "surveyDate"),
]


def _assert_not_submitted(form_page, api):
    assert not form_page.alert_appears(timeout=1), "form should not have been submitted"
    assert form_page.current_path == "/survey"
    assert api.count() == 0


@pytest.mark.parametrize("field, element_id", REQUIRED_FIELDS, ids=[f for f, _ in REQUIRED_FIELDS])
def test_missing_required_field_blocks_submission(form_page, api, field, element_id):
    survey = make_survey(**{field: ""})

    form_page.open().fill(survey)
    form_page.submit()

    if field == "interestSource":
        # The radios have no `name`, so browsers disagree on enforcing `required`
        # (Chrome does not). Either the browser or the Vue check must reject it.
        if not form_page.validity(form_page.field(element_id))["valueMissing"]:
            assert form_page.interest_error() == "Please select how you became interested in the university"
    else:
        assert form_page.validity(form_page.field(element_id))["valueMissing"]
        assert not form_page.form_is_valid()
    _assert_not_submitted(form_page, api)


def test_fewer_than_two_liked_items_shows_error(form_page, api):
    form_page.open().fill(make_survey(likedMost=["students"]))
    form_page.submit()

    assert form_page.likes_error() == "Please select at least two things you liked about the campus"
    _assert_not_submitted(form_page, api)


def test_email_without_domain_suffix_is_rejected(form_page, api):
    # "student@gmu" passes the browser's type=email check but not the app's own rule.
    form_page.open().fill(make_survey(email="student@gmu"))
    form_page.submit()

    assert form_page.is_marked_invalid("email")
    assert form_page.error_for("email") == "Please enter a valid email address"
    _assert_not_submitted(form_page, api)


@pytest.mark.parametrize("bad_phone", ["7039931000", "703.993.1000", "(703) 993-1000", "abc-def-ghij"])
def test_badly_formatted_phone_is_rejected(form_page, api, bad_phone):
    form_page.open().fill(make_survey(phoneNumber=bad_phone))
    form_page.submit()

    assert form_page.validity(form_page.field("phoneNumber"))["patternMismatch"]
    _assert_not_submitted(form_page, api)


def test_zip_must_be_five_digits(form_page, api):
    form_page.open()

    # maxlength stops a sixth digit from being typed at all.
    form_page.type(form_page.field("zip"), "220301234")
    assert form_page.value_of(form_page.field("zip")) == "22030"

    # Letters are blocked by the pattern.
    form_page.fill(make_survey(zip="22a3b"))
    form_page.submit()
    assert form_page.validity(form_page.field("zip"))["patternMismatch"]
    _assert_not_submitted(form_page, api)


def test_app_validation_shows_every_message_when_browser_checks_are_off(form_page, api):
    form_page.open()
    form_page.disable_browser_validation()
    form_page.set_survey_date("")

    form_page.submit()

    messages = form_page.error_messages()
    for expected in (
        "First name is required",
        "Last name is required",
        "Address is required",
        "City is required",
        "State is required",
        "ZIP code is required",
        "Phone number is required",
        "Email is required",
        "Please select at least two things you liked about the campus",
        "Please select how you became interested in the university",
        "Please select your recommendation likelihood",
        "Survey date is required",
    ):
        assert expected in messages
    for field in ("firstName", "zip", "email", "recommendation", "surveyDate"):
        assert form_page.is_marked_invalid(field), field
    _assert_not_submitted(form_page, api)
