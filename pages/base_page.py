class BasePage:
    def __init__(self, page):
        self.page = page

    def goto(self, url):
        self.page.goto(url)

    def wait_for_visible(self, locator, timeout=10000):
        locator.wait_for(state="visible", timeout=timeout)
