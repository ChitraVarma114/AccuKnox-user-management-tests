import re
from pages.base_page import BasePage


class AdminPage(BasePage):
    """Page object for Admin > User Management module.

    Selectors below were captured with `playwright codegen` against the
    live OrangeHRM demo instance, not guessed — this is the reliable way
    to keep this file in sync with the real DOM.
    """

    def __init__(self, page):
        super().__init__(page)
        self.admin_menu = page.get_by_role("link", name="Admin")
        self.add_button = page.get_by_role("button", name=" Add")
        self.save_button = page.get_by_role("button", name="Save")
        self.search_button = page.get_by_role("button", name="Search")

    # ---------- navigation ----------
    def open_admin_module(self):
        self.admin_menu.click()
        self.wait_for_visible(self.add_button)

    # ---------- add ----------
    def add_user(self, role: str, employee_hint: str, employee_option_text: str,
                 status: str, username: str, password: str):
        """
        employee_hint: text typed into the autocomplete (e.g. "Test")
        employee_option_text: the exact option text that appears in the
            dropdown for a real employee seeded on your instance
            (e.g. "TestEmpN2 LastN2") — check this by typing the hint
            in the real UI and copying what shows up.
        """
        self.add_button.click()

        # User Role dropdown — first "-- Select --" on the Add User form
        self.page.locator("div").filter(
            has_text=re.compile(r"^-- Select --$")
        ).nth(2).click()
        self.page.get_by_role("option", name=role).click()

        # Employee Name autocomplete
        employee_input = self.page.get_by_role("textbox", name="Type for hints...")
        employee_input.click()
        employee_input.fill(employee_hint)
        self.page.get_by_role("option", name=employee_option_text).first.click()

        # Status dropdown — remaining "-- Select --" after role is chosen
        self.page.get_by_text("-- Select --").click()
        self.page.get_by_role("option", name=status).click()

        # Username / Password / Confirm Password — in DOM order
        self.page.get_by_role("textbox").nth(2).fill(username)
        self.page.get_by_role("textbox").nth(3).fill(password)
        self.page.get_by_role("textbox").nth(4).fill(password)

        self.save_button.click()
        # Confirm we're back on the user list (Add form has closed)
        self.wait_for_visible(self.add_button)

    # ---------- search ----------
    def search_user(self, username: str):
        self.page.get_by_role("textbox").nth(1).fill(username)
        self.search_button.click()
        self.page.wait_for_load_state("networkidle")

    def has_results(self) -> bool:
        """True if the search returned at least one row, False if OrangeHRM
        shows its standard 'No Records Found' empty state."""
        self.page.wait_for_load_state("networkidle")
        no_records = self.page.get_by_text("No Records Found")
        try:
            no_records.wait_for(state="visible", timeout=5000)
            return False
        except Exception:
            return True

    # ---------- edit ----------
    def open_first_result(self):
        # In each row, the action icons are: trash (delete) LEFT, pencil (edit)
        # RIGHT. So the edit/pencil button is the LAST icon button in the row.
        self.page.locator("div.oxd-table-card").first.wait_for(
            state="visible", timeout=15000
        )
        edit_btn = self.page.locator(
            "div.oxd-table-card"
        ).first.locator("button.oxd-icon-button").last
        edit_btn.click()

    def edit_username(self, new_username: str):
        # On the edit page, wait for the form, then update the username field.
        username_field = self.page.get_by_role("textbox").nth(2)
        username_field.wait_for(state="visible", timeout=15000)
        username_field.fill("")
        username_field.fill(new_username)
        self.page.get_by_role("button", name="Save").click()
        # After save, OrangeHRM shows a success toast and returns to the list.
        # Wait for the toast rather than the table (more reliable timing).
        try:
            self.page.get_by_text("Successfully Updated").wait_for(
                state="visible", timeout=10000
            )
        except Exception:
            # Toast may disappear quickly; fall back to waiting for the URL
            # to return to the user-list view.
            self.page.wait_for_url("**/viewSystemUsers", timeout=15000)

    # ---------- delete ----------
    def delete_first_result(self):
        # The trash (delete) icon is the FIRST icon button in the row (left of
        # the pencil/edit icon).
        self.page.locator("div.oxd-table-card").first.wait_for(
            state="visible", timeout=15000
        )
        delete_btn = self.page.locator(
            "div.oxd-table-card"
        ).first.locator("button.oxd-icon-button").first
        delete_btn.click()
        self.page.get_by_role("button", name=" Yes, Delete").click()
