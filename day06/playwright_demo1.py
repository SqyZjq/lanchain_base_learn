from playwright.sync_api import Page, expect

def test_login_with_admin_credentials(page: Page):
    page.goto("/")

    username_input = page.get_by_placeholder("Username")
    password_input = page.get_by_placeholder("Password")
    login_button = page.get_by_role("button", name="Login")

    username_input.fill("Admin")
    password_input.fill("admin123")
    login_button.click()

    expect(page).to_have_url("/web/index.php/dashboard/index")
    expect(page.get_by_role("heading", name="Dashboard")).to_be_visible()