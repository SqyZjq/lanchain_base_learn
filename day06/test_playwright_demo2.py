from playwright.sync_api import Page, expect

LOGIN_PATH = "/web/index.php/auth/login"

def test_login_invalid_credentials(page: Page):
    page.goto(LOGIN_PATH)
    expect(page.get_by_placeholder("Username")).to_be_visible()
    page.get_by_placeholder("Username").fill("wronguser")
    page.get_by_placeholder("Password").fill("wrongpass")
    page.get_by_role("button", name="Login").click()
    expect(page.locator(".oxd-alert-content-text")).to_have_text("Invalid credentials")

def test_login_empty_username_password(page: Page):
    page.goto(LOGIN_PATH)
    expect(page.get_by_role("button", name="Login")).to_be_visible()
    page.get_by_role("button", name="Login").click()
    expect(page.locator(".oxd-text--span")).to_have_text("Required")

def test_login_empty_password(page: Page):
    page.goto(LOGIN_PATH)
    expect(page.get_by_placeholder("Username")).to_be_visible()
    page.get_by_placeholder("Username").fill("Admin")
    page.get_by_role("button", name="Login").click()
    expect(page.locator(".oxd-text--span")).to_have_text("Required")

def test_login_empty_username(page: Page):
    page.goto(LOGIN_PATH)
    expect(page.get_by_placeholder("Password")).to_be_visible()
    page.get_by_placeholder("Password").fill("admin123")
    page.get_by_role("button", name="Login").click()
    expect(page.locator(".oxd-text--span")).to_have_text("Required")