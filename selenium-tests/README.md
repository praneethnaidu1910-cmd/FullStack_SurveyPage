# Selenium end-to-end tests

Browser tests for the Campus Survey app, written in Python with PyTest and
Selenium WebDriver. They drive the real Vue frontend against the real Spring
Boot backend and MySQL database.

## What is covered

20 test functions (33 cases once parametrized):

| File | What it checks |
|------|----------------|
| `tests/test_create_survey.py` | Submitting a valid survey, saving every field, the Reset button |
| `tests/test_view_surveys.py` | Empty list message, list rows and badges, the details modal |
| `tests/test_edit_survey.py` | Prefilled edit form, saving changes, Cancel, a survey that doesn't exist |
| `tests/test_delete_survey.py` | Confirming and cancelling a delete |
| `tests/test_validation.py` | Every required field, fewer than 2 "liked" items, bad email, phone and ZIP, the app's own error messages |
| `tests/test_navigation.py` | Navbar and home-page links |

## Layout

```
selenium-tests/
├── conftest.py          # browser setup, CLI options, screenshot-on-failure hook
├── pages/               # page objects: one class per page
│   ├── base_page.py         # waits, clicks, alerts, navbar
│   ├── survey_fields.py     # the fields shared by the create and edit forms
│   ├── home_page.py
│   ├── survey_form_page.py
│   ├── survey_list_page.py
│   └── survey_edit_page.py
├── tests/               # the tests, one file per feature
└── utils/
    ├── api_client.py    # REST client used to reset and seed data
    └── data.py          # test data builder
```

The tests never touch locators directly; they call page-object methods such as
`form_page.fill(survey)` or `list_page.request_delete(name)`.

Each test starts from an empty database: an autouse fixture deletes every
survey through the REST API first. Tests that need existing data create it
through the API too (the `seed` fixture), so each one only drives the UI it is
checking.

## Running locally

Start MySQL, the backend and the frontend as described in the main README, so
that the app is at `http://localhost:8081` and the API at
`http://localhost:8080`. Then:

```bash
cd selenium-tests
pip install -r requirements.txt
pytest                      # headless Chrome
pytest --browser firefox    # headless Firefox
pytest --headed             # watch the browser
pytest -m validation        # one group: create, view, edit, delete, validation, navigation
```

Options (each also readable from an environment variable):

| Option | Env var | Default |
|--------|---------|---------|
| `--browser` | `BROWSER` | `chrome` |
| `--base-url` | `BASE_URL` | `http://localhost:8081` |
| `--api-url` | `API_URL` | `http://localhost:8080/api/surveys` |

Selenium Manager downloads a matching driver automatically. To use a specific
browser or driver binary, set `CHROME_BINARY` / `CHROMEDRIVER_PATH` or
`FIREFOX_BINARY` / `GECKODRIVER_PATH`.

## Reports and screenshots

* An HTML report is written to `reports/report.html`.
* When a test fails, a screenshot is saved to `reports/screenshots/<browser>/`
  and embedded in the report next to the failure.

## CI

`.github/workflows/selenium-tests.yml` runs the suite on every push and pull
request, in headless Chrome and headless Firefox in parallel. It starts MySQL
as a service container, builds and starts the backend and frontend, then runs
the suite. The HTML report, failure screenshots and server logs are uploaded as
the `selenium-report-chrome` and `selenium-report-firefox` artifacts.

## A note on the form's validation

The form validates in two layers: HTML5 attributes (`required`, `pattern`,
`type="email"`) in the browser, then the Vue component's `validateForm()`. The
tests check both. One finding: the "How did you become interested" radio
buttons have no `name` attribute, so Chrome does not enforce their `required`
and only the Vue check stops the submit. Adding `name="interestSource"` to the
radios would make the browser check work too.
