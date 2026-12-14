"""Editing a survey at /surveys/<id>/edit."""
import pytest

pytestmark = pytest.mark.edit


def test_edit_page_is_prefilled_with_saved_values(seed, list_page, edit_page):
    survey = seed(likedMost=["campus", "atmosphere"], interestSource="other", recommendation="Unlikely")

    list_page.open()
    list_page.edit(f"{survey['firstName']} {survey['lastName']}")
    page = edit_page(survey["id"])
    page.wait_for_path(page.path)
    page.wait_until_loaded()

    assert "Edit Survey" in page.heading()
    data = page.read()
    for key in ("firstName", "lastName", "address", "city", "state", "zip",
                "phoneNumber", "email", "interestSource", "recommendation", "comments"):
        assert data[key] == survey[key], key
    assert sorted(data["likedMost"]) == ["atmosphere", "campus"]
    assert data["surveyDate"] == survey["surveyDate"]


def test_saving_changes_updates_list_and_backend(seed, edit_page, list_page, api):
    survey = seed()
    page = edit_page(survey["id"]).open()

    page.type(page.field("firstName"), "Grace")
    page.type(page.field("email"), "grace.hopper@example.com")
    page.choose_recommendation("Unlikely")
    alert_text = page.save_and_accept_alert()

    assert "Survey for Grace updated successfully" in alert_text
    list_page.wait_for_path("/surveys")
    list_page.wait_until_loaded()
    row = list_page.rows()[0]
    assert row["name"] == f"Grace {survey['lastName']}"
    assert row["email"] == "grace.hopper@example.com"
    assert row["recommendation"] == "Unlikely"

    saved = api.get(survey["id"])
    assert saved["firstName"] == "Grace"
    assert saved["address"] == survey["address"], "untouched fields must be kept"


def test_cancel_leaves_survey_unchanged(seed, edit_page, list_page, api):
    survey = seed()
    page = edit_page(survey["id"]).open()

    page.type(page.field("firstName"), "Changed")
    page.cancel()

    list_page.wait_for_path("/surveys")
    list_page.wait_until_loaded()
    assert list_page.names() == [f"{survey['firstName']} {survey['lastName']}"]
    assert api.get(survey["id"])["firstName"] == survey["firstName"]


def test_editing_missing_survey_shows_error(edit_page, list_page):
    page = edit_page(999999).open()

    assert "may not exist or has been deleted" in page.load_error()

    page.back_to_surveys()
    list_page.wait_for_path("/surveys")
