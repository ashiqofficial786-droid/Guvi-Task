import time
import pytest

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

HOME_URL = "https://www.guvi.in/"
SIGN_IN_URL = "https://www.guvi.in/sign-in/"

# Locators
LOGIN_LINK = (By.ID, "login-btn")
EMAIL_FIELD = (By.ID, "email")
PASSWORD_FIELD = (By.ID, "password")
LOGIN_BUTTON = (By.XPATH, "//form[@id='login-form']//a[@id='login-btn']")


def open_login_page(driver):
    driver.get(HOME_URL)

    # Robust locator fallback strategy
    try:
        login_link = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located(LOGIN_LINK)
        )
    except Exception:
        login_link = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.LINK_TEXT, "Login"))
        )

    # Use JavaScript click to bypass overlay/banner blockages on the home page
    driver.execute_script("arguments[0].click();", login_link)

    # Handle cases where the login target opens up in a new browser tab/window
    WebDriverWait(driver, 10).until(
        lambda d: len(d.window_handles) > 1 or "sign-in" in d.current_url
    )
    if len(driver.window_handles) > 1:
        driver.switch_to.window(driver.window_handles[-1])

    # Wait until the active URL points to the sign-in area
    WebDriverWait(driver, 20).until(
        EC.url_contains("sign-in")
    )


def submit_login(driver, email, password):
    driver.get(SIGN_IN_URL)

    email_box = WebDriverWait(driver, 20).until(
        EC.visibility_of_element_located(EMAIL_FIELD)
    )
    email_box.clear()
    email_box.send_keys(email)

    password_box = WebDriverWait(driver, 20).until(
        EC.visibility_of_element_located(PASSWORD_FIELD)
    )
    password_box.clear()
    password_box.send_keys(password)

    # Click the login submission button
    WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable(LOGIN_BUTTON)
    ).click()


def test_login_button_url(driver):
    open_login_page(driver)

    # Check that 'sign-in' is part of the final active context URL
    WebDriverWait(driver, 20).until(
        EC.url_contains("sign-in")
    )
    assert "sign-in" in driver.current_url


def test_fields_visible_and_enabled(driver):
    driver.get(SIGN_IN_URL)

    email_element = WebDriverWait(driver, 20).until(
        EC.visibility_of_element_located(EMAIL_FIELD)
    )
    password_element = WebDriverWait(driver, 20).until(
        EC.visibility_of_element_located(PASSWORD_FIELD)
    )

    assert email_element.is_displayed() and email_element.is_enabled()
    assert password_element.is_displayed() and password_element.is_enabled()


def test_submit_with_valid_credentials(driver):
    email = "ashiqofficial786@gmail.com"
    password = "Inara@123"

    submit_login(driver, email, password)

    # Wait for the browser URL context to change away from the sign-in URL string
    WebDriverWait(driver, 20).until(
        lambda d: "sign-in" not in d.current_url
    )

    assert "sign-in" not in driver.current_url


def test_submit_with_invalid_credentials(driver):
    submit_login(
        driver,
        "dummy@gmail.com",
        "wrongpassword123"
    )

    # Small structural delay to allow dynamic error rendering to complete
    time.sleep(2)
    assert "sign-in" in driver.current_url


def test_submit_with_empty_fields(driver):
    driver.get(SIGN_IN_URL)

    WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable(LOGIN_BUTTON)
    ).click()

    time.sleep(2)
    assert "sign-in" in driver.current_url