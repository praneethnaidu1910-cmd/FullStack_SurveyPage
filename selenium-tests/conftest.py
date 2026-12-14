"""Shared PyTest fixtures and hooks for the Selenium suite.

* ``--browser chrome|firefox`` picks the browser (default: chrome, or $BROWSER).
* Browsers run headless unless ``--headed`` is passed.
* Every test starts with an empty database (all surveys removed via the REST API).
* When a test fails, a screenshot is saved to ``reports/screenshots/<browser>/``
  and embedded in the HTML report.
"""
import base64
import os
import re
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService

from pages.home_page import HomePage
from pages.survey_edit_page import SurveyEditPage
from pages.survey_form_page import SurveyFormPage
from pages.survey_list_page import SurveyListPage
from utils.api_client import SurveyApiClient
from utils.data import make_survey

ROOT = Path(__file__).parent
SCREENSHOT_DIR = ROOT / "reports" / "screenshots"


def pytest_addoption(parser):
    parser.addoption(
        "--browser",
        action="store",
        default=os.getenv("BROWSER", "chrome"),
        choices=("chrome", "firefox"),
        help="Browser to run the tests in.",
    )
    parser.addoption(
        "--base-url",
        action="store",
        default=os.getenv("BASE_URL", "http://localhost:8081"),
        help="URL of the Vue frontend.",
    )
    parser.addoption(
        "--api-url",
        action="store",
        default=os.getenv("API_URL", "http://localhost:8080/api/surveys"),
        help="URL of the Spring Boot surveys endpoint.",
    )
    parser.addoption(
        "--headed",
        action="store_true",
        default=False,
        help="Show the browser window instead of running headless.",
    )


@pytest.fixture(scope="session")
def browser_name(request):
    return request.config.getoption("--browser")


@pytest.fixture(scope="session")
def base_url(request):
    return request.config.getoption("--base-url").rstrip("/")


@pytest.fixture(scope="session")
def api(request):
    return SurveyApiClient(request.config.getoption("--api-url"))


def _build_chrome(headless):
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1400,1000")
    if os.getenv("CHROME_BINARY"):
        options.binary_location = os.environ["CHROME_BINARY"]
    service = ChromeService(executable_path=os.getenv("CHROMEDRIVER_PATH")) if os.getenv("CHROMEDRIVER_PATH") else ChromeService()
    return webdriver.Chrome(options=options, service=service)


def _build_firefox(headless):
    options = webdriver.FirefoxOptions()
    if headless:
        options.add_argument("-headless")
    options.add_argument("--width=1400")
    options.add_argument("--height=1000")
    if os.getenv("FIREFOX_BINARY"):
        options.binary_location = os.environ["FIREFOX_BINARY"]
    service = FirefoxService(executable_path=os.getenv("GECKODRIVER_PATH")) if os.getenv("GECKODRIVER_PATH") else FirefoxService()
    return webdriver.Firefox(options=options, service=service)


@pytest.fixture
def driver(request, browser_name):
    headless = not request.config.getoption("--headed")
    drv = _build_chrome(headless) if browser_name == "chrome" else _build_firefox(headless)
    drv.set_window_size(1400, 1000)
    drv.implicitly_wait(0)  # explicit waits only, via the page objects
    yield drv
    drv.quit()


@pytest.fixture(autouse=True)
def clean_database(api):
    """Every test starts from an empty survey table."""
    api.delete_all()
    yield


@pytest.fixture
def seed(api):
    """Create surveys through the API: ``seed()`` or ``seed(firstName="X")``."""

    def _seed(**overrides):
        return api.create(make_survey(**overrides))

    return _seed


# ---- page objects ----------------------------------------------------------
@pytest.fixture
def home_page(driver, base_url):
    return HomePage(driver, base_url)


@pytest.fixture
def form_page(driver, base_url):
    return SurveyFormPage(driver, base_url)


@pytest.fixture
def list_page(driver, base_url):
    return SurveyListPage(driver, base_url)


@pytest.fixture
def edit_page(driver, base_url):
    """Factory: ``edit_page(survey_id)`` returns an (unopened) edit page object."""
    return lambda survey_id: SurveyEditPage(driver, base_url, survey_id)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when not in ("setup", "call") or not report.failed:
        return

    drv = item.funcargs.get("driver")
    if drv is None:
        return

    browser = item.config.getoption("--browser")
    folder = SCREENSHOT_DIR / browser
    folder.mkdir(parents=True, exist_ok=True)
    safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", item.nodeid)
    path = folder / f"{safe_name}.png"
    try:
        # A pending alert blocks screenshots; dismiss it first so we still get one.
        try:
            drv.switch_to.alert.dismiss()
        except Exception:
            pass
        png = drv.get_screenshot_as_png()
    except Exception as exc:  # browser may already be gone
        item.config._screenshot_errors = getattr(item.config, "_screenshot_errors", []) + [str(exc)]
        return
    path.write_bytes(png)

    pytest_html = item.config.pluginmanager.getplugin("html")
    if pytest_html is not None:
        extras = getattr(report, "extras", [])
        extras.append(pytest_html.extras.image(base64.b64encode(png).decode(), "Screenshot on failure"))
        extras.append(pytest_html.extras.url(drv.current_url, "Page URL"))
        report.extras = extras


def pytest_html_report_title(report):
    report.title = "Campus Survey App: Selenium E2E Report"


def pytest_configure(config):
    # Shown in the "Environment" table of the HTML report.
    try:
        from pytest_metadata.plugin import metadata_key

        config.stash[metadata_key]["Browser"] = config.getoption("--browser")
        config.stash[metadata_key]["Base URL"] = config.getoption("--base-url")
    except Exception:
        pass
