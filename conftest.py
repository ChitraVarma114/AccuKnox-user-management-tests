import pytest


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 1440, "height": 900}}


@pytest.fixture(autouse=True)
def set_default_timeout(page):
    page.set_default_timeout(60000)  # 60s instead of default 30s
    page.set_default_navigation_timeout(60000)
