"""Deleting a survey from the list page."""
import pytest

pytestmark = pytest.mark.delete


def test_confirmed_delete_removes_survey(seed, list_page, api):
    keep = seed()
    remove = seed()
    remove_name = f"{remove['firstName']} {remove['lastName']}"

    list_page.open()
    prompt = list_page.request_delete(remove_name)
    assert remove_name in prompt
    alert_text = list_page.confirm_delete()

    assert "deleted successfully" in alert_text
    list_page.wait.until(lambda d: list_page.row_count() == 1)
    assert list_page.names() == [f"{keep['firstName']} {keep['lastName']}"]
    assert [s["id"] for s in api.list()] == [keep["id"]]


def test_cancelled_delete_keeps_survey(seed, list_page, api):
    survey = seed()
    name = f"{survey['firstName']} {survey['lastName']}"

    list_page.open()
    list_page.request_delete(name)
    list_page.cancel_delete()

    assert list_page.names() == [name]
    assert api.count() == 1

    # Still there after a reload.
    list_page.open()
    assert list_page.names() == [name]
