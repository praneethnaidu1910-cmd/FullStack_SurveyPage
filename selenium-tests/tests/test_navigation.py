"""Routing between pages through the navbar and the home page cards."""
import pytest

pytestmark = pytest.mark.navigation


def test_home_cards_and_navbar_reach_every_page(home_page, form_page, list_page):
    home_page.open()
    assert "GMU Computer Science Department" in home_page.heading()
    assert home_page.active_nav_text() == "Home"

    home_page.take_survey()
    form_page.wait_for_path("/survey")
    form_page.wait_until_loaded()
    assert form_page.active_nav_text() == "Student Survey"

    form_page.go_to_survey_list()
    list_page.wait_for_path("/surveys")
    list_page.wait_until_loaded()
    assert list_page.active_nav_text() == "List All Surveys"

    list_page.go_home()
    home_page.wait_for_path("/")
    home_page.view_surveys()
    list_page.wait_for_path("/surveys")
    list_page.wait_until_loaded()
