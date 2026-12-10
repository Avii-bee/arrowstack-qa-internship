# Task 2: Automated End-to-End Test Suite (Selenium WebDriver + Pytest)

## Overview
This automated test suite converts high-priority functional, negative, and regression scenarios from **Task 1** into repeatable browser tests using **Python**, **Selenium WebDriver**, and **Pytest**.

## Automated Coverage
1. **`test_tc01_valid_standard_user_login`**: Validates successful login and catalog rendering (`6` items).
2. **`test_tc02_locked_out_user_negative_login`**: Validates error handling and access denial for `locked_out_user`.
3. **`test_tc08_sort_products_price_low_to_high`**: Validates dynamic ascending price sorting (`$7.99` to `$49.99`).
4. **`test_tc11_add_to_cart_and_badge_persistence`**: Validates cart state updates and badge counter persistence across navigation.
5. **`test_tc18_tc19_end_to_end_checkout_and_tax_calculation`**: Validates end-to-end checkout form submission, 8% tax calculation (`$39.98 + $3.20 = $43.18`), and order confirmation.

## Setup & Execution Instructions
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run automated suite and generate standalone HTML report
pytest test_ecommerce_e2e.py -v --html=execution_report.html --self-contained-html
