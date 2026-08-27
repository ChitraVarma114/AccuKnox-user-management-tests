from pages.base_page import BasePage

LOGIN_URL = "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"


class LoginPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.username_input = page.get_by_placeholder("Username")
        self.password_input = page.get_by_placeholder("Password")
        self.login_button = page.get_by_role("button", name="Login")

    def login(self, username: str, password: str):
        self.goto(LOGIN_URL)
        self.wait_for_visible(self.username_input)
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.login_button.click()
        # dashboard header confirms successful login
        self.page.get_by_text("Dashboard").first.wait_for(state="visible", timeout=15000)
        self._dismiss_password_reminder_if_present()

    def _dismiss_password_reminder_if_present(self):
        """OrangeHRM sometimes shows a 'Reset Password' reminder modal right
        after login. Close it so it doesn't block later steps."""
        close_button = self.page.get_by_role("button", name="×")
        try:
            close_button.wait_for(state="visible", timeout=3000)
            close_button.click()
        except Exception:
            pass  # modal didn't appear this run — nothing to dismiss
