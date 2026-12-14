"""Creating a survey through the form at /survey."""
import pytest

from utils.data import make_survey

pytestmark = pytest.mark.create


def test_submitting_valid_survey_shows_success_and_lists_it(form_page, list_page):
    survey = make_survey()

    form_page.open().fill(survey)
    alert_text = form_page.submit_and_accept_alert()

    assert "submitted successfully" in alert_text
    list_page.wait_for_path("/surveys")
    list_page.wait_until_loaded()
    rows = list_page.rows()
    assert len(rows) == 1
    assert rows[0]["name"] == f"{survey['firstName']} {survey['lastName']}"
    assert rows[0]["email"] == survey["email"]
    assert rows[0]["recommendation"] == survey["recommendation"]


def test_submitted_survey_is_saved_with_every_field(form_page, api):
    survey = make_survey(
        likedMost=["location", "atmosphere", "sports"],
        interestSource="internet",
        recommendation="Likely",
        comments="Loved the library.",
        surveyDate="2026-11-20",
    )

    form_page.open().fill(survey)
    alert_text = form_page.submit_and_accept_alert()

    saved = api.list()
    assert len(saved) == 1
    record = saved[0]
    assert f"#{record['id']}" in alert_text
    for key in ("firstName", "lastName", "address", "city", "state", "zip",
                "phoneNumber", "email", "interestSource", "recommendation", "comments"):
        assert record[key] == survey[key], key
    assert sorted(record["likedMost"]) == sorted(survey["likedMost"])
    assert record["surveyDate"].startswith("2026-11-20")


def test_reset_button_clears_every_field(form_page, api):
    form_page.open().fill(make_survey())

    form_page.reset()

    data = form_page.read()
    for key in ("firstName", "lastName", "address", "city", "state", "zip",
                "phoneNumber", "email", "interestSource", "recommendation", "comments"):
        assert data[key] == "", key
    assert data["likedMost"] == []
    assert data["surveyDate"] != "", "survey date should go back to today's date"
    assert api.count() == 0
