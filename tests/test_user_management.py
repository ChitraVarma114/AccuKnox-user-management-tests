import time
import pytest
from pages.login_page import LoginPage
from pages.admin_page import AdminPage

ADMIN_USERNAME = "Admin"
ADMIN_PASSWORD = "admin123"

# Unique suffix per test session so usernames never collide with leftover
# accounts from previous runs (the demo site accumulates test data).
_SUFFIX = str(int(time.time()))
NEW_USERNAME = f"testuser_{_SUFFIX}"
EDITED_USERNAME = f"testuser_{_SUFFIX}_edited"
TEST_PASSWORD = "Test@1234"


@pytest.fixture
def admin_page(page):
    login = LoginPage(page)
    login.login(ADMIN_USERNAME, ADMIN_PASSWORD)
    admin = AdminPage(page)
    admin.open_admin_module()
    return admin


def test_navigate_to_admin_module(admin_page):
    assert admin_page.add_button.is_visible()


def test_add_new_user(admin_page):
    admin_page.add_user(
        role="ESS",
        employee_hint="Test",
        employee_option_text="Test Employee",  # confirmed real employee on this instance
        status="Enabled",
        username=NEW_USERNAME,
        password=TEST_PASSWORD,
    )
    admin_page.open_admin_module()
    admin_page.search_user(NEW_USERNAME)
    assert admin_page.has_results() is True


def test_search_created_user(admin_page):
    admin_page.search_user(NEW_USERNAME)
    assert admin_page.has_results() is True


def test_edit_user_details(admin_page):
    admin_page.search_user(NEW_USERNAME)
    admin_page.open_first_result()
    admin_page.edit_username(EDITED_USERNAME)


def test_validate_updated_details(admin_page):
    admin_page.search_user(EDITED_USERNAME)
    assert admin_page.has_results() is True


def test_delete_user(admin_page):
    admin_page.search_user(EDITED_USERNAME)
    admin_page.delete_first_result()
    admin_page.search_user(EDITED_USERNAME)
    assert admin_page.has_results() is False
