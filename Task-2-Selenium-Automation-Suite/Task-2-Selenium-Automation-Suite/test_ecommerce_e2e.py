import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

BASE_URL = "https://www.saucedemo.com/"


@pytest.fixture
def driver():
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")

    service = Service(ChromeDriverManager().install())
    browser = webdriver.Chrome(service=service, options=chrome_options)
    browser.get(BASE_URL)
    yield browser
    browser.quit()


def login(driver, username, password):
    wait = WebDriverWait(driver, 10)
    wait.until(EC.visibility_of_element_located((By.ID, "user-name"))).send_keys(username)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.ID, "login-button").click()


def test_tc01_valid_standard_user_login(driver):
    """Verify standard_user logs in and loads the 6-item product catalog."""
    login(driver, "standard_user", "secret_sauce")
    WebDriverWait(driver, 10).until(EC.url_contains("/inventory.html"))
    products = driver.find_elements(By.CLASS_NAME, "inventory_item")
    assert len(products) == 6, f"Expected 6 products, found {len(products)}"


def test_tc02_locked_out_user_negative_login(driver):
    """Verify locked_out_user is blocked with the expected error banner."""
    login(driver, "locked_out_user", "secret_sauce")
    error_el = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-test='error']"))
    )
    assert "Sorry, this user has been locked out" in error_el.text


def test_tc08_sort_products_price_low_to_high(driver):
    """Verify price sorting reorders items ascending from $7.99 to $49.99."""
    login(driver, "standard_user", "secret_sauce")
    dropdown = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CLASS_NAME, "product_sort_container"))
    )
    Select(dropdown).select_by_value("lohi")

    price_elements = driver.find_elements(By.CLASS_NAME, "inventory_item_price")
    prices = [float(el.text.replace("$", "")) for el in price_elements]
    assert prices == sorted(prices), f"Prices not sorted ascending: {prices}"


def test_tc11_add_to_cart_and_badge_persistence(driver):
    """Verify adding an item updates cart badge to 1 and persists in cart view."""
    login(driver, "standard_user", "secret_sauce")
    WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.ID, "add-to-cart-sauce-labs-backpack"))
    ).click()

    badge = driver.find_element(By.CLASS_NAME, "shopping_cart_badge")
    assert badge.text == "1"

    driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()
    cart_item = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.CLASS_NAME, "inventory_item_name"))
    )
    assert cart_item.text == "Sauce Labs Backpack"


def test_tc18_tc19_end_to_end_checkout_and_tax_calculation(driver):
    """Verify full checkout flow, 8% tax calculation, and order confirmation."""
    login(driver, "standard_user", "secret_sauce")
    wait = WebDriverWait(driver, 10)

    # Add Backpack ($29.99) + Bike Light ($9.99)
    wait.until(EC.element_to_be_clickable((By.ID, "add-to-cart-sauce-labs-backpack"))).click()
    driver.find_element(By.ID, "add-to-cart-sauce-labs-bike-light").click()

    # Open Cart -> Checkout
    driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()
    wait.until(EC.element_to_be_clickable((By.ID, "checkout"))).click()

    # Fill Customer Information
    wait.until(EC.visibility_of_element_located((By.ID, "first-name"))).send_keys("Avii")
    driver.find_element(By.ID, "last-name").send_keys("Pragvanshi")
    driver.find_element(By.ID, "postal-code").send_keys("385001")
    driver.find_element(By.ID, "continue").click()

    # Validate Subtotal ($39.98) + 8% Tax ($3.20) = Total ($43.18)
    total_text = wait.until(
        EC.visibility_of_element_located((By.CLASS_NAME, "summary_total_label"))
    ).text
    assert "43.18" in total_text, f"Unexpected order total: {total_text}"

    # Complete Order
    driver.find_element(By.ID, "finish").click()
    confirmation = wait.until(
        EC.visibility_of_element_located((By.CLASS_NAME, "complete-header"))
    ).text
    assert "Thank you for your order!" in confirmation
  
