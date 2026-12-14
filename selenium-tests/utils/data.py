"""Test data builders."""
import uuid


def unique_suffix():
    return uuid.uuid4().hex[:6]


def make_survey(**overrides):
    """A complete, valid survey. Names get a unique suffix so rows are easy to find."""
    suffix = unique_suffix()
    survey = {
        "firstName": f"Ada{suffix}",
        "lastName": "Lovelace",
        "address": "4400 University Dr",
        "city": "Fairfax",
        "state": "VA",
        "zip": "22030",
        "phoneNumber": "703-993-1000",
        "email": f"ada.{suffix}@example.com",
        "surveyDate": "2026-12-01",
        "likedMost": ["students", "campus"],
        "interestSource": "friends",
        "recommendation": "Very Likely",
        "comments": "Great tour guides.",
    }
    survey.update(overrides)
    return survey
