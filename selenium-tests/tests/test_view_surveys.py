"""Listing surveys at /surveys and viewing one in the details modal."""
import pytest

pytestmark = pytest.mark.view


def test_empty_list_shows_message_and_create_link(list_page, form_page):
    list_page.open()

    assert "No surveys have been submitted yet" in list_page.empty_message()
    assert list_page.row_count() == 0

    list_page.click_create_survey()
    form_page.wait_for_path("/survey")
    assert "Campus Visit Survey" in form_page.heading()


def test_list_shows_one_row_per_survey(seed, list_page):
    surveys = [
        seed(recommendation="Very Likely"),
        seed(recommendation="Likely"),
        seed(recommendation="Unlikely"),
    ]

    list_page.open()

    rows = list_page.rows()
    assert [r["number"] for r in rows] == ["1", "2", "3"]
    assert {r["name"] for r in rows} == {f"{s['firstName']} {s['lastName']}" for s in surveys}
    assert {r["email"] for r in rows} == {s["email"] for s in surveys}

    # Each recommendation gets its own badge colour.
    expected_badges = {"Very Likely": "bg-success", "Likely": "bg-info", "Unlikely": "bg-warning"}
    for s in surveys:
        badge = list_page.recommendation_badge_class(f"{s['firstName']} {s['lastName']}")
        assert expected_badges[s["recommendation"]] in badge


def test_view_modal_shows_full_survey_details(seed, list_page):
    survey = seed(
        address="10 Patriot Circle",
        city="Arlington",
        zip="22201",
        phoneNumber="571-555-0199",
        likedMost=["dorms", "sports"],
        interestSource="television",
        comments="Friendly staff.",
    )
    name = f"{survey['firstName']} {survey['lastName']}"

    list_page.open()
    details = list_page.view(name)

    for expected in (
        f"Name: {name}",
        "Address: 10 Patriot Circle",
        "City: Arlington",
        "ZIP: 22201",
        "Phone: 571-555-0199",
        f"Email: {survey['email']}",
        "Liked Most: dorms, sports",
        "Interest Source: television",
        "Comments: Friendly staff.",
    ):
        assert expected in details

    list_page.close_details()


def test_view_modal_shows_placeholder_when_no_comments(seed, list_page):
    survey = seed(comments="")

    list_page.open()
    details = list_page.view(f"{survey['firstName']} {survey['lastName']}")

    assert "Comments: No comments provided" in details
