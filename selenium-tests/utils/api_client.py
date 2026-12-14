"""Thin wrapper over the Spring Boot REST API, used to seed and inspect test data.

Driving setup through the API keeps each UI test focused on the one
behaviour it checks, and makes tests independent of each other.
"""
import requests


class SurveyApiClient:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.trust_env = False  # never send localhost traffic through a proxy

    def list(self):
        resp = self.session.get(self.base_url, timeout=10)
        resp.raise_for_status()
        return resp.json()

    def get(self, survey_id):
        resp = self.session.get(f"{self.base_url}/{survey_id}", timeout=10)
        resp.raise_for_status()
        return resp.json()

    def create(self, survey):
        resp = self.session.post(self.base_url, json=survey, timeout=10)
        resp.raise_for_status()
        return resp.json()

    def delete(self, survey_id):
        resp = self.session.delete(f"{self.base_url}/{survey_id}", timeout=10)
        resp.raise_for_status()

    def delete_all(self):
        for survey in self.list():
            self.delete(survey["id"])

    def count(self):
        return len(self.list())
